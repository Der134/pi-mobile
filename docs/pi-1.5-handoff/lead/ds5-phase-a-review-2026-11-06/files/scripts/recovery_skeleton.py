#!/usr/bin/env python
"""Recovery readiness skeleton (Phase A, no device): read-only release identity checks,
version/assetVersion mapping, and an executable dry-run for the formal upgrade/recovery pairing.

Never installs, never touches a device, never reads user auth/config contents.
Outputs <taskroot>/evidence/RECOVERY-READINESS.json
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

EV = TASKROOT / "evidence"
WORK = TASKROOT / "work"
AAPT = "D:/Android/sdk/build-tools/36.0.0/aapt.exe"
APKSIGNER = "D:/Android/sdk/build-tools/36.0.0/apksigner.bat"
JAVA_HOME = "C:/Program Files/Java/jdk-22"
RELEASES = Path(r"F:\workspace\pi-mobile\pipocket\releases")
RELEASE_KEYSTORE = Path(r"F:\workspace\pipocket-rel-build\releases\pipocket-release.keystore")
REAL_KEYPROPS = Path(r"F:\workspace\pi-mobile\pipocket\app\android\key.properties")
BASELINE_DEBUG_APK = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\pipocket-engine16-lead-debug.apk")
PRECHECK_APK = WORK / "precheck" / "artifact" / "pipocket-engine17-ds5precheck-debug.apk"

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def badging(apk, tag):
    r = run_op("recovery-badging-" + tag, [AAPT, "dump", "badging", str(apk)])
    out = Path(r["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    pm = re.search(r"package: name='([^']+)'", out)
    vm = re.search(r"versionCode='(\d+)' versionName='([^']+)'", out)
    abis = [ln for ln in out.splitlines() if ln.startswith("native-code")]
    return {"exit": r["exit"], "packageName": pm.group(1) if pm else None,
            "versionCode": int(vm.group(1)) if vm else None,
            "versionName": vm.group(2) if vm else None, "nativeCode": abis,
            "log": r["stdoutLog"]}

def certs(apk, tag):
    os.environ.setdefault("JAVA_HOME", JAVA_HOME)
    r = run_op("recovery-apksigner-" + tag, [APKSIGNER, "verify", "--verbose", "--print-certs", str(apk)])
    out = Path(r["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    hs = [h.lower() for h in re.findall(r"certificate SHA-256 digest: ([0-9a-fA-F]+)", out)]
    dns = re.findall(r"Signer #1 certificate DN: (.+)", out)
    return {"verifyExit": r["exit"], "certSha256": hs, "dn": dns, "log": r["stdoutLog"]}

def main():
    EV.mkdir(parents=True, exist_ok=True)
    problems = []
    blocked = []
    result = {"classification": "FACT", "generatedAt": now_iso(),
              "scope": "recovery readiness skeleton only; nothing installed or swapped",
              "deviceOperations": "none (DS5 Phase A is host-only; device phase is DS6/leader-gated)"}
    # ---- 1. current release identity (read-only) ----
    latest = RELEASES / "pipocket-v1.4.4-reviewed-arm64-release.apk"
    if not latest.is_file():
        latest = None
    result["currentRelease"] = {}
    if latest:
        if sha_file(latest) != "ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7":
            raise ValueError("pinned release APK hash mismatch")
        info = badging(latest, "current-release")
        sig = certs(latest, "current-release")
        result["currentRelease"] = {"path": str(latest), "sha256": sha_file(latest), "bytes": latest.stat().st_size,
                                    "identity": info, "signature": sig,
                                    "trust": "existing release artifact, read-only"}
        if info["exit"] != 0 or sig["verifyExit"] != 0 or not sig["certSha256"]:
            problems.append("release identity/signature query failed")
        if info.get("packageName") != "com.pipocket.pipoc":
            problems.append("current release package is not com.pipocket.pipoc")
    else:
        problems.append("no release APK found")
    # historical hash ledger (read-only)
    ledger = RELEASES / "HASH-LEDGER.tsv"
    result["hashLedger"] = {"path": str(ledger), "exists": ledger.is_file(),
                            "sha256": sha_file(ledger) if ledger.is_file() else None}
    # ---- 2. signing material inventory (no secrets printed, no password use) ----
    keystore = {"path": str(RELEASE_KEYSTORE), "exists": RELEASE_KEYSTORE.is_file()}
    if RELEASE_KEYSTORE.is_file():
        keystore.update({"bytes": RELEASE_KEYSTORE.stat().st_size, "sha256": sha_file(RELEASE_KEYSTORE)})
    keyprops = {"path": str(REAL_KEYPROPS), "exists": REAL_KEYPROPS.is_file()}
    if REAL_KEYPROPS.is_file():
        keyprops["sha256"] = sha_file(REAL_KEYPROPS)
        keyprops["hashedOnlyNotParsedPrintedOrCopied"] = True
    result["signingMaterials"] = {"releaseKeystore": keystore, "appKeyProperties": keyprops,
                                  "note": "existence/hash only; bytes read for SHA256; contents not parsed, printed or copied"}
    # ---- 3. baseline + precheck identity ----
    result["baselineDebugApk"] = {"path": str(BASELINE_DEBUG_APK), "exists": BASELINE_DEBUG_APK.is_file()}
    if BASELINE_DEBUG_APK.is_file():
        result["baselineDebugApk"].update({"sha256": sha_file(BASELINE_DEBUG_APK), "bytes": BASELINE_DEBUG_APK.stat().st_size,
                                           "identity": badging(BASELINE_DEBUG_APK, "baseline-debug")})
    result["precheckApk"] = {"path": str(PRECHECK_APK), "exists": PRECHECK_APK.is_file()}
    if PRECHECK_APK.is_file():
        result["precheckApk"].update({"sha256": sha_file(PRECHECK_APK), "bytes": PRECHECK_APK.stat().st_size,
                                      "identity": badging(PRECHECK_APK, "precheck-debug"),
                                      "signature": certs(PRECHECK_APK, "precheck-debug")})
    # ---- 4. version / assetVersion mapping ----
    project = json.loads((TASKROOT / "evidence" / "REPACK.json").read_text(encoding="utf-8"))
    precheck_build = (EV / "PRECHECK-BUILD.json")
    pubspec = WORK / "precheck" / "app" / "pubspec.yaml"
    version_line = None
    if pubspec.is_file():
        for ln in pubspec.read_text(encoding="utf-8").splitlines():
            if ln.strip().startswith("version:"):
                version_line = ln.strip()
                break
    mapping = {
        "sourcePubspec": version_line,
        "sourceBaselineEngineAssetVersion": 16,
        "installedDeviceEngineAssetVersion": None,
        "installedDeviceEvidence": "UNKNOWN: DS6 must read the actual target package identity and marker",
        "provisionalPrecheckEngineAssetVersion": project["asset17"]["assetVersion"],
        "provisionalPrecheckPiTgzSha256": project["asset17"]["sha256"],
        "provisionalPrecheckEngineManifestSha256": project["asset17"]["engineManifest"]["sha256"],
        "formalCandidateRequirement": {
            "package": "com.pipocket.pipoc",
            "versionCode": "> max(installed release versionCode) for upgrade; must be decided by leader, not assumed",
            "signature": "must equal current release signer certificate",
            "assetVersion": "unique integer > 16 and > provisional 17; never reuse a version number with different engine bytes",
            "recoveryPair": "same package and certificate; recovery versionCode > candidate versionCode; recovery assetVersion > candidate assetVersion; approved known-good code/assets rebuilt with fresh version identities; never uninstall",
        },
        "currentReleaseVersionCode": result["currentRelease"].get("identity", {}).get("versionCode"),
    }
    if mapping["currentReleaseVersionCode"] is not None:
        mapping["formalCandidateRequirement"]["versionCode"] = "> max(%d reference artifact, actual installed versionCode); allocate after device snapshot" % mapping["currentReleaseVersionCode"]
    result["versionMapping"] = mapping
    # ---- 5. session/config preservation canary (isolated synthetic dataset) ----
    canary = WORK / "recovery" / "canary-dataset"
    canary.mkdir(parents=True, exist_ok=True)
    canary_files = {
        "settings.json": json.dumps({"providers": [{"id": "faux-provider", "baseUrl": "http://127.0.0.1:1/v1", "apiKey": "sk-faux-canary-NOT-REAL"}],
                                     "theme": 21, "canaryToken": "ds5-canary-1"}, ensure_ascii=False, indent=2),
        "auth.json": json.dumps({"faux": {"type": "api_key", "key": "sk-faux-canary-NOT-REAL"}}, indent=2),
        "models.json": json.dumps({"providers": {"faux": {"models": [{"id": "faux-model", "name": "Faux"}]}}}, indent=2),
        "session-canary.json": json.dumps({"canaryToken": "ds5-canary-1", "note": "synthetic; not user data"}, indent=2),
    }
    canary_records = {}
    for name, content in canary_files.items():
        p = canary / name
        p.write_bytes(content.encode("utf-8"))
        canary_records[name] = {"sha256": sha_file(p), "bytes": p.stat().st_size}
    result["preservationCanary"] = {
        "dataset": str(canary), "files": canary_records,
        "masking": "synthetic sk-faux values only; never read user auth.json or real config",
        "plannedSwapTest": [
            "precondition: same package com.pipocket.pipoc, candidate versionCode > installed, same cert",
            "seed synthetic dataset into app-private config paths on an isolated device profile",
            "install candidate over existing release (in-place upgrade), launch once",
            "assert canary tokens unchanged (settings/auth/models) and session canary readable",
            "failure recovery: install the approved higher-version same-certificate recovery APK in place, without uninstalling or clearing data",
            "relaunch via the actual App entry; verify restored approved engine bytes plus unchanged synthetic config/session hashes and actual consumption",
        ],
        "notExecuted": True,
        "blockedUntil": "leader-approved final signed APK pair and device phase (DS6), not Phase A",
    }
    # ---- 6. executable skeleton status flags ----
    result["readiness"] = {
        "releaseIdentityRead": bool(result["currentRelease"]),
        "releaseKeystorePresent": keystore["exists"],
        "appKeyPropertiesPresent": keyprops["exists"],
        "baselineDebugApkPresent": result["baselineDebugApk"]["exists"],
        "precheckApkPresent": result["precheckApk"]["exists"],
        "finalFormalApkPresent": False,
        "finalRecoveryPairAssembled": False,
        "deviceSwapExecuted": False,
    }
    for k in ("finalFormalApkPresent", "finalRecoveryPairAssembled", "deviceSwapExecuted"):
        if not result["readiness"][k]:
            blocked.append(k)
    # expected gaps only; these are blockers by design in Phase A
    result["openGaps"] = blocked
    result["problems"] = problems
    result["verdict"] = "READY-WITH-OPEN-ITEMS" if not problems else "FAIL"
    (EV / "RECOVERY-READINESS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "currentRelease": {k: result["currentRelease"].get("identity", {}).get(k) for k in ("packageName", "versionCode", "versionName")},
                      "currentReleaseCert": result["currentRelease"].get("signature", {}).get("certSha256"),
                      "keystorePresent": keystore["exists"],
                      "precheckApk": result["precheckApk"].get("sha256"),
                      "versionMapping": {k: mapping[k] for k in ("sourcePubspec", "sourceBaselineEngineAssetVersion", "installedDeviceEngineAssetVersion", "provisionalPrecheckEngineAssetVersion")},
                      "openGaps": blocked, "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
