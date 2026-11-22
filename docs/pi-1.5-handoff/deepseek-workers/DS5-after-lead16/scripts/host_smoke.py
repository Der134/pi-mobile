#!/usr/bin/env python
"""Host smoke on the exact bytes shipped inside the precheck APK:
extract APK-inner pi.tgz/npm.tgz, verify against source asset17/asset16, run the real
dist/bundle/cli.js launcher and the real npm CLI, and load the six bundled extension
package metadata. No model calls, no auth, no network.

Evidence out: <taskroot>/evidence/HOST-SMOKE.json
"""
import hashlib
import json
import os
import shutil
import sys
import tarfile
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

EV = TASKROOT / "evidence"
WORK = TASKROOT / "work" / "host-smoke"
APK = TASKROOT / "work" / "precheck" / "artifact" / "pipocket-engine17-ds5precheck-debug.apk"
ASSET17 = TASKROOT / "work" / "repack" / "pi.tgz"
ASSET16_NPM = TASKROOT / "source" / "app" / "assets" / "engine" / "npm.tgz"
NODE = "D:/Programs/nodejs/node.exe"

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

def safe_extract(tgz, dest):
    with tarfile.open(tgz) as t:
        bad = []
        for m in t.getmembers():
            name = m.name.replace("\\", "/")
            parts = [p for p in name.split("/") if p not in ("", ".")]
            if name.startswith("/") or ".." in parts or m.issym() or m.islnk():
                bad.append(name)
        if bad:
            raise SystemExit("unsafe tar members: " + repr(bad[:5]))
        t.extractall(dest)
    return sorted(p for p in dest.rglob("*") if p.is_file())

def main():
    problems = []
    result = {"classification": "FACT", "generatedAt": now_iso(),
              "scope": "host smoke on APK-inner engine bytes; no device, no model request, no user credentials"}
    WORK.mkdir(parents=True, exist_ok=True)
    home = WORK / "home"
    run_dir = WORK / "run"
    home.mkdir(exist_ok=True)
    run_dir.mkdir(exist_ok=True)
    os.environ["HOME"] = str(home)
    os.environ["USERPROFILE"] = str(home)
    result["isolatedHome"] = str(home)
    # ---- 1. pull engine assets out of the APK and bind hashes ----
    with zipfile.ZipFile(APK) as z:
        assert z.testzip() is None
        pi_bytes = z.read("assets/flutter_assets/assets/engine/pi.tgz")
        npm_bytes = z.read("assets/flutter_assets/assets/engine/npm.tgz")
        manifest_bytes = z.read("assets/flutter_assets/assets/engine/engine_manifest.json")
    (WORK / "apk-pi.tgz").write_bytes(pi_bytes)
    (WORK / "apk-npm.tgz").write_bytes(npm_bytes)
    result["apkInnerAssets"] = {
        "pi.tgz": {"sha256": sha_bytes(pi_bytes), "bytes": len(pi_bytes),
                   "expectedAsset17": sha_file(ASSET17),
                   "matchAsset17": sha_bytes(pi_bytes) == sha_file(ASSET17)},
        "npm.tgz": {"sha256": sha_bytes(npm_bytes), "bytes": len(npm_bytes),
                    "expectedAsset16": sha_file(ASSET16_NPM),
                    "matchAsset16": sha_bytes(npm_bytes) == sha_file(ASSET16_NPM)},
        "engine_manifest.json": {"sha256": sha_bytes(manifest_bytes), "content": manifest_bytes.decode("utf-8")},
    }
    if not result["apkInnerAssets"]["pi.tgz"]["matchAsset17"]:
        problems.append("APK inner pi.tgz != asset17")
    if not result["apkInnerAssets"]["npm.tgz"]["matchAsset16"]:
        problems.append("APK inner npm.tgz != asset16")
    # ---- 2. extract both archives ----
    pi_ext = WORK / "pi"
    if pi_ext.exists():
        shutil.rmtree(pi_ext)
    pi_files = safe_extract(WORK / "apk-pi.tgz", pi_ext)
    npm_ext = WORK / "npm"
    if npm_ext.exists():
        shutil.rmtree(npm_ext)
    npm_files = safe_extract(WORK / "apk-npm.tgz", npm_ext)
    pi_apk = pi_ext / "pi-apk"
    npm_root = npm_ext / "npm"
    result["extraction"] = {"piFiles": len(pi_files), "npmFiles": len(npm_files)}
    if len(pi_files) != 6422:
        problems.append("APK-inner pi extraction files %d != 6422" % len(pi_files))
    if len(npm_files) != 15529:
        problems.append("APK-inner npm extraction files %d != 15529" % len(npm_files))
    bundle = pi_apk / "dist" / "bundle"
    bundle_files = sorted(p for p in bundle.rglob("*") if p.is_file())
    result["apkInnerBundle"] = {"files": len(bundle_files), "cliLauncherSha256": sha_file(bundle / "cli.js")}
    if len(bundle_files) != 82:
        problems.append("APK-inner bundle files %d != 82" % len(bundle_files))
    # ---- 3. real CLI launcher ----
    cli = bundle / "cli.js"
    cli_version = run_op("host-actual-cli-version", [NODE, str(cli), "--version"], cwd=str(run_dir), timeout=180)
    cli_version_out = Path(cli_version["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    cli_version_err = Path(cli_version["stderrLog"]).read_text(encoding="utf-8", errors="replace")
    cli_help = run_op("host-actual-cli-help", [NODE, str(cli), "--help"], cwd=str(run_dir), timeout=180)
    cli_help_out = Path(cli_help["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    result["actualCli"] = {
        "entry": str(cli), "entrySha256": sha_file(cli),
        "version": {"exit": cli_version["exit"], "stdoutTail": cli_version_out[-500:],
                    "stderrTail": cli_version_err[-800:], "log": cli_version["stdoutLog"]},
        "help": {"exit": cli_help["exit"], "stdoutHead": cli_help_out[:800],
                 "log": cli_help["stdoutLog"]},
    }
    if cli_version["exit"] != 0 and cli_help["exit"] != 0:
        problems.append("actual CLI launcher failed both --version and --help")
    # ---- 4. real npm CLI ----
    npm_cli = npm_root / "bin" / "npm-cli.js"
    npmv = run_op("host-npm-cli-version", [NODE, str(npm_cli), "--version"], cwd=str(npm_root), timeout=180)
    npmv_out = Path(npmv["stdoutLog"]).read_text(encoding="utf-8", errors="replace").strip()
    result["actualNpmCli"] = {"entry": str(npm_cli), "entrySha256": sha_file(npm_cli),
                              "exit": npmv["exit"], "stdout": npmv_out,
                              "stderrTail": Path(npmv["stderrLog"]).read_text(encoding="utf-8", errors="replace")[-500:],
                              "log": npmv["stdoutLog"]}
    if npmv["exit"] != 0:
        problems.append("npm CLI exit %d" % npmv["exit"])
    if "11.19.0" not in npmv_out:
        problems.append("npm CLI version != 11.19.0: %r" % npmv_out)
    # ---- 5. six bundled extension packages metadata load ----
    ext_root = npm_root / "pipocket-extensions"
    six = ["@juicesharp/rpiv-ask-user-question", "@juicesharp/rpiv-todo", "pi-lens",
           "pi-powerline-footer", "pi-subagents", "pi-web-access"]
    node_code = "const fs=require('fs'),ph=require('path');const base=%s;const out={};for(const n of %s){const p=ph.join(base,'node_modules',n,'package.json');const j=JSON.parse(fs.readFileSync(p,'utf8'));out[n]={version:j.version,name:j.name,main:j.main||null}}console.log(JSON.stringify(out));" % (
        json.dumps(str(ext_root)), json.dumps(six))
    six_run = run_op("host-six-package-load", [NODE, "-e", node_code], cwd=str(ext_root), timeout=180)
    six_out = Path(six_run["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    six_err = Path(six_run["stderrLog"]).read_text(encoding="utf-8", errors="replace")
    six_data = None
    try:
        six_data = json.loads(six_out)
    except Exception:
        pass
    expected_versions = {"@juicesharp/rpiv-ask-user-question": "2.15.0", "@juicesharp/rpiv-todo": "2.15.0",
                         "pi-lens": "4.4.8", "pi-powerline-footer": "0.22.0", "pi-subagents": "0.84.0",
                         "pi-web-access": "0.46.0"}
    got_versions = {k: (v or {}).get("version") for k, v in (six_data or {}).items()}
    result["sixPackages"] = {"entryCwd": str(ext_root), "exit": six_run["exit"],
                             "loaded": six_data, "expected": expected_versions,
                             "versionsMatch": got_versions == expected_versions,
                             "stderrTail": six_err[-500:], "log": six_run["stdoutLog"]}
    if six_run["exit"] != 0 or got_versions != expected_versions:
        problems.append("six extension package metadata load/version mismatch")
    # ---- 6. inherited DS4 evidence on identical runtime bytes ----
    result["inheritedEvidence"] = {
        "reason": "APK-inner bundle bytes are byte-identical to the DS4 delivered runtime ZIP (verified in DS4-INCREMENT.json), so DS4 host results apply by byte identity and are cited, not re-executed",
        "ds4BundleZipSha256": "ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87",
        "ds4Evidence": ["REGISTRY-RED.json", "REGISTRY-GREEN.json", "MODULE-CHECKS.json",
                        "SCHEMA-MAIN-CLI-rebuilt.json", "P2-six-load.json", "P4-powerline-matrix.json",
                        "P8-ask-todo-dialogs.json", "TSC-SUMMARY.json"],
        "notReExecutedHere": ["schemaDocuments registry red/green matrix", "11 fixed schema CLI cases",
                              "six-package main-function load", "powerline matrix", "tsc type checks"],
    }
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "HOST-SMOKE.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "apkInner": {k: {kk: vv for kk, vv in v.items() if kk in ("sha256", "matchAsset17", "matchAsset16")} for k, v in result["apkInnerAssets"].items()},
                      "extraction": result["extraction"], "bundle": result["apkInnerBundle"],
                      "cli": {"versionExit": cli_version["exit"], "helpExit": cli_help["exit"]},
                      "npm": {"exit": npmv["exit"], "stdout": npmv_out},
                      "six": {"exit": six_run["exit"], "versions": got_versions, "match": result["sixPackages"]["versionsMatch"]},
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
