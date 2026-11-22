#!/usr/bin/env python
"""P7-3: verify the built debug APK corresponds to the corrected source and assets.

Checks (all recorded in checks/P7-apk.json):
  * package identity is the DS2-R4 debug overlay, ABI arm64-v8a, version 1.4.4+253
  * zip integrity, apksigner verification
  * every engine asset in the APK is byte-identical to the build-mirror source asset,
    including the candidate lens tgz/manifest (v3, 1691 members) and the fixed
    pi.tgz / npm.tgz / engine_manifest.json hashes
  * native libs match the fixed jniLibs bytes (libast_grep.so ea4964..., libnode.so)
  * kernel_blob.bin differs from the FINAL16 baseline kernel (so the new Dart code is
    really inside) and contains new-code marker strings
  * APK sha differs from the FINAL16 candidate APK (stale-copy guard)
"""
import hashlib
import json
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
APK = os.path.join(ROOT, "work", "candidate-apk", "pipocket-ds2r4-debug.apk")
MIRROR = os.path.join(ROOT, "work", "build-mirror", "app")
OUT = os.path.join(ROOT, "checks", "P7-apk.json")
LOGS = os.path.join(ROOT, "logs")
EXPECT = {
    "pi.tgz": "0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505",
    "npm.tgz": "cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866",
    "engine_manifest.json": "31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2",
    "lens-assets.tgz": "293c31cd8f3af17393e3ecee60e493f3d655af6c87bfce760438841e00ee531b",
    "lens-assets-manifest.json": "c50df5e3559fa2cb7656ae6f99a88c1c667cfaae031fde0b1a7b8344dbb0510a",
}
NATIVE = {
    "lib/arm64-v8a/libast_grep.so": "ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def",
}
FINAL16_APK_SHA = "59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a"
BASELINE_KERNEL_SHA = "16da18f8d4497bb8fd3ddc8fc3f48a077bc27e6e985b40c3f6693266ae758ab7"


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run(argv, timeout=180):
    cp = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=timeout,
                        env={**os.environ, "JAVA_HOME": "C:/Program Files/Java/jdk-22"})
    return {"argv": argv, "exit": cp.returncode, "stdout": cp.stdout[-6000:],
            "stderr": cp.stderr[-3000:]}


def main():
    os.makedirs(LOGS, exist_ok=True)
    problems = []
    out = {"apk": APK, "expected": EXPECT, "problems": problems}
    if not os.path.isfile(APK):
        sys.exit("apk missing")
    out["bytes"] = os.path.getsize(APK)
    out["sha256"] = sha256_file(APK)
    out["differentFromFinal16"] = out["sha256"] != FINAL16_APK_SHA
    if not out["differentFromFinal16"]:
        problems.append("apk-sha-equals-final16")
    badging = run([r"D:\Android\sdk\build-tools\36.0.0\aapt.exe",
                   "dump", "badging", APK])
    signature = run([r"D:\Android\sdk\build-tools\36.0.0\apksigner.bat",
                     "verify", "--verbose", "--print-certs", APK])
    with open(os.path.join(LOGS, "P7-apk-badging.stdout.txt"), "w", encoding="utf-8") as f:
        f.write(badging["stdout"] + badging["stderr"])
    with open(os.path.join(LOGS, "P7-apk-signature.stdout.txt"), "w", encoding="utf-8") as f:
        f.write(signature["stdout"] + signature["stderr"])
    out["badging"] = {"exit": badging["exit"], "text": badging["stdout"][:3000]}
    out["signature"] = {"exit": signature["exit"], "text": signature["stdout"][:3000]}
    if badging["exit"] != 0:
        problems.append("aapt-badging-failed")
    if signature["exit"] != 0:
        problems.append("apksigner-verify-failed")
    text = badging["stdout"]
    out["package"] = "com.pipocket.pipoc.ds2r4.debug"
    out["identity"] = {
        "packageMatches": "package: name='com.pipocket.pipoc.ds2r4.debug'" in text,
        "abiMatches": "native-code: 'arm64-v8a'" in text,
        "versionCode253": "versionCode='253'" in text,
        "versionName": "1.4.4-debug" if "versionName='1.4.4-debug'" in text else None,
    }
    for key, value in out["identity"].items():
        if key == "versionName":
            if value is None:
                problems.append("versionName-not-1.4.4-debug")
        elif not value:
            problems.append("identity-" + key)
    assets = {}
    kernel = {}
    with zipfile.ZipFile(APK) as zf:
        out["zipTest"] = zf.testzip() is None
        if not out["zipTest"]:
            problems.append("apk-zip-test-failed")
        names = zf.namelist()
        for name, expect in EXPECT.items():
            member = "assets/flutter_assets/assets/engine/" + name
            if member not in names:
                problems.append("missing-asset:" + name)
                continue
            data = zf.read(member)
            src_path = os.path.join(MIRROR, "assets", "engine", name)
            src_bytes = open(src_path, "rb").read()
            assets[name] = {
                "member": member, "bytes": len(data),
                "sha256": sha256_bytes(data), "expectedSha256": expect,
                "matchesExpected": sha256_bytes(data) == expect,
                "matchesMirrorSource": data == src_bytes,
            }
            if not assets[name]["matchesExpected"]:
                problems.append("apk-asset-hash-mismatch:" + name)
            if not assets[name]["matchesMirrorSource"]:
                problems.append("apk-asset-not-from-mirror:" + name)
        for member, expect in NATIVE.items():
            if member not in names:
                problems.append("missing-native:" + member)
                continue
            data = zf.read(member)
            assets[member] = {"member": member, "bytes": len(data),
                              "sha256": sha256_bytes(data),
                              "matchesExpected": sha256_bytes(data) == expect}
            if not assets[member]["matchesExpected"]:
                problems.append("apk-native-hash-mismatch:" + member)
        if "lib/arm64-v8a/libnode.so" in names:
            node_sha = sha256_bytes(zf.read("lib/arm64-v8a/libnode.so"))
            jni = os.path.join(MIRROR, "android", "app", "src", "main", "jniLibs",
                               "arm64-v8a", "libnode.so")
            assets["lib/arm64-v8a/libnode.so"] = {
                "sha256": node_sha,
                "matchesMirrorJni": node_sha == sha256_file(jni),
            }
            if node_sha != sha256_file(jni):
                problems.append("apk-libnode-not-from-jniLibs")
        kernel_members = [n for n in names if n.endswith("kernel_blob.bin")]
        out["kernelMembers"] = kernel_members
        if len(kernel_members) != 1:
            problems.append("kernel-blob-member-count")
        else:
            blob = zf.read(kernel_members[0])
            sha = sha256_bytes(blob)
            markers = {}
            for marker in (b"engineHeapNodeOptions", b"managed tools dir",
                           b"PIPOCKET_ENGINE_HEAP_MB", b"lens \xe5\x8f\x97\xe7\xae\xa1\xe5\xb7\xa5\xe5\x85\xb7"):
                markers[marker.decode("utf-8", "replace")] = blob.count(marker)
            kernel = {
                "member": kernel_members[0], "bytes": len(blob), "sha256": sha,
                "differsFromBaseline": sha != BASELINE_KERNEL_SHA,
                "baselineSha256": BASELINE_KERNEL_SHA,
                "markerCounts": markers,
            }
            if not kernel["differsFromBaseline"]:
                problems.append("kernel-identical-to-baseline")
            if markers.get("engineHeapNodeOptions", 0) < 1:
                problems.append("kernel-missing-new-heap-code-marker")
            if markers.get("PIPOCKET_ENGINE_HEAP_MB", 0) != 0:
                problems.append("kernel-still-has-removed-env-switch")
            out["kernel"] = kernel
    out["assets"] = assets
    out["ok"] = not problems
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "sha256": out["sha256"], "bytes": out["bytes"],
        "identity": out["identity"],
        "signatureExit": signature["exit"],
        "assets": {k: {"sha256": v.get("sha256"), "ok": v.get("matchesExpected", v.get("matchesMirrorJni"))}
                   for k, v in assets.items()},
        "kernel": kernel,
        "differentFromFinal16": out["differentFromFinal16"],
        "problems": problems,
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    main()
