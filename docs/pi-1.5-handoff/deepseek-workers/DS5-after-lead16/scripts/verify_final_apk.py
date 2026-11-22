#!/usr/bin/env python
"""Final APK binding checker (design + executable). Verifies an APK's internal engine assets,
lens assets, manifest identity, ABI, and signer certificate against a frozen source tree and
expected identity. Does not install or touch any device.

Usage:
  verify_final_apk.py --apk <apk> --source-app <app source dir with assets/engine>
                      --expect-package <pkg> --expect-version-code <n> --expect-cert-sha256 <sha>
                      --phase <label> --out <json> [--expect-asset-version <n>]
"""
import argparse
import hashlib
import json
import os
import re
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, now_iso

AAPT = "D:/Android/sdk/build-tools/36.0.0/aapt.exe"
APKSIGNER = "D:/Android/sdk/build-tools/36.0.0/apksigner.bat"
JAVA_HOME = "C:/Program Files/Java/jdk-22"
ASSET_NAMES = ["pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz"]

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", required=True)
    ap.add_argument("--source-app", required=True)
    ap.add_argument("--expect-package", required=True)
    ap.add_argument("--expect-version-code", type=int, required=True)
    ap.add_argument("--expect-cert-sha256", default=None)
    ap.add_argument("--expect-asset-version", type=int, default=None)
    ap.add_argument("--phase", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    apk = Path(args.apk).resolve()
    app = Path(args.source_app).resolve()
    problems = []
    result = {"classification": "FACT", "generatedAt": now_iso(), "phase": args.phase,
              "argv": sys.argv, "apk": str(apk), "sourceApp": str(app)}
    result["apkFile"] = {"sha256": sha_file(apk), "bytes": apk.stat().st_size}
    src_assets = app / "assets" / "engine"
    os.environ["JAVA_HOME"] = JAVA_HOME
    badging = run_op("final-apk-badging-" + args.phase, [AAPT, "dump", "badging", str(apk)])
    badging_out = Path(badging["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    pm = re.search(r"package: name='([^']+)'", badging_out)
    vm = re.search(r"versionCode='(\d+)' versionName='([^']+)'", badging_out)
    pkg = pm.group(1) if pm else None
    vcode = int(vm.group(1)) if vm else None
    vname = vm.group(2) if vm else None
    abi_lines = [ln for ln in badging_out.splitlines() if ln.startswith("native-code")]
    result["identity"] = {"packageName": pkg, "expectedPackage": args.expect_package,
                          "versionCode": vcode, "expectedVersionCode": args.expect_version_code,
                          "versionName": vname, "nativeCode": abi_lines}
    if pkg != args.expect_package:
        problems.append("package mismatch")
    if vcode != args.expect_version_code:
        problems.append("versionCode mismatch")
    sig = run_op("final-apk-apksigner-" + args.phase, [APKSIGNER, "verify", "--verbose", "--print-certs", str(apk)])
    sig_out = Path(sig["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    cert_hashes = re.findall(r"certificate SHA-256 digest: ([0-9a-fA-F]+)", sig_out)
    signer = {"verifyExit": sig["exit"], "certSha256": [h.lower() for h in cert_hashes],
              "log": sig["stdoutLog"]}
    result["signature"] = signer
    if sig["exit"] != 0:
        problems.append("apksigner verify failed")
    if args.expect_cert_sha256 and args.expect_cert_sha256.lower() not in [h.lower() for h in cert_hashes]:
        problems.append("signer certificate does not match expected certificate")
    asset_records = {}
    with zipfile.ZipFile(apk) as z:
        bad = z.testzip()
        names = z.namelist()
        natives = sorted({n.split("/")[-1] for n in names if n.startswith("lib/")})
        abi_dirs = sorted({n.split("/")[1] for n in names if n.startswith("lib/")})
        for name in ASSET_NAMES:
            member = "assets/flutter_assets/assets/engine/" + name
            matches = [n for n in names if n == member]
            if len(matches) != 1:
                problems.append("missing asset member: " + member)
                continue
            data = z.read(member)
            src = (src_assets / name).read_bytes()
            asset_records[name] = {"inApkSha256": sha_bytes(data), "inApkBytes": len(data),
                                   "sourceSha256": sha_bytes(src), "sourceBytes": len(src),
                                   "sourceEqualsApk": data == src}
            if data != src:
                problems.append("asset mismatch: " + name)
        result["internals"] = {"zipTest": "clean" if bad is None else "BAD:" + str(bad),
                               "memberCount": len(names), "abiDirs": abi_dirs,
                               "natives": natives, "assets": asset_records,
                               "noticePresent": any("NOTICE" in n for n in names),
                               "licenseClosureFiles": [n for n in names if "NOTICE" in n or "LICENSE" in n][:12]}
    if result["internals"]["zipTest"] != "clean":
        problems.append("APK zip test failed")
    if result["internals"]["abiDirs"] != ["arm64-v8a"]:
        problems.append("unexpected ABI dirs")
    manifest_src = json.loads((src_assets / "engine_manifest.json").read_text(encoding="utf-8"))
    result["engineManifest"] = manifest_src
    if args.expect_asset_version is not None and manifest_src.get("assetVersion") != args.expect_asset_version:
        problems.append("assetVersion mismatch")
    result["threeWayBinding"] = {name: {"source": rec["sourceSha256"], "inApk": rec["inApkSha256"],
                                        "equal": rec["sourceEqualsApk"]} for name, rec in asset_records.items()}
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"], "package": pkg, "versionCode": vcode,
                      "certSha256": signer["certSha256"],
                      "assets": {k: v["inApkSha256"] for k, v in asset_records.items()},
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
