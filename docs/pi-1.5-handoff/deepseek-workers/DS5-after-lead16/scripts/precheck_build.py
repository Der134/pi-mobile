#!/usr/bin/env python
"""Isolated precheck debug build: overlay provisional asset17 onto the FINAL16 candidate app source,
analyze, build arm64 debug APK in the D-isolated tree with scoped env, then verify APK internals.

Evidence out: <taskroot>/evidence/PRECHECK-BUILD.json
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ops import run_op, TASKROOT, now_iso

WORK = TASKROOT / "work"
EV = TASKROOT / "evidence"
APP = WORK / "precheck" / "app"
REPACK = WORK / "repack"
FLUTTER = "F:/flutter-sdk/bin/flutter.bat"
DART = "F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe"
AAPT = "D:/Android/sdk/build-tools/36.0.0/aapt.exe"
APKSIGNER = "D:/Android/sdk/build-tools/36.0.0/apksigner.bat"
JAVA_HOME = "C:/Program Files/Java/jdk-22"
SDK = "D:/Android/sdk"
PUB_CACHE = "C:/Users/12648/AppData/Local/Pub/Cache"
GRADLE_HOME = "F:/Gradle"

def sha_file(p, chunk=1 << 20):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()

def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def build_env():
    allow = {k: v for k, v in os.environ.items()
             if not any(s in k.upper() for s in ("TOKEN", "SECRET", "API_KEY", "CREDENTIAL", "PASSWORD"))}
    local = WORK / "precheck" / "isolated-localappdata"
    local.mkdir(parents=True, exist_ok=True)
    allow.update({
        "JAVA_HOME": JAVA_HOME,
        "ANDROID_HOME": SDK,
        "ANDROID_SDK_ROOT": SDK,
        "GRADLE_USER_HOME": GRADLE_HOME,
        "LOCALAPPDATA": str(local),
        "PUB_CACHE": PUB_CACHE,
        "DART_SUPPRESS_ANALYTICS": "true",
        "TEMP": r"D:\PiAndroidTemp\temp",
        "TMP": r"D:\PiAndroidTemp\temp",
        "TMPDIR": r"D:\PiAndroidTemp\temp",
    })
    return allow

def main():
    EV.mkdir(parents=True, exist_ok=True)
    result = {"classification": "FACT", "generatedAt": now_iso(),
              "scope": "isolated precheck debug package, provisional asset17, NOT a final DS5 SKU and not for device acceptance"}
    problems = []
    assert APP.is_dir(), APP
    env = build_env()
    os.environ.update(env)  # children inherit scoped vars; PATH and the rest are kept
    result["environment"] = {"JAVA_HOME": JAVA_HOME, "ANDROID_HOME": SDK, "GRADLE_USER_HOME": GRADLE_HOME,
                             "PUB_CACHE": PUB_CACHE, "LOCALAPPDATA_scoped": env["LOCALAPPDATA"],
                             "TEMP": env["TEMP"], "TMP": env["TMP"], "TMPDIR": env["TMPDIR"],
                             "flutter": FLUTTER, "dart": DART,
                             "note": "process-scoped only; no global env or shared Gradle/SDK mutation"}
    # ---- A. prestate ----
    assets_dir = APP / "assets" / "engine"
    pre_assets = {}
    for name in ["pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz", "lens-assets-manifest.json"]:
        p = assets_dir / name
        pre_assets[name] = {"sha256": sha_file(p) if p.is_file() else None,
                            "bytes": p.stat().st_size if p.is_file() else None}
    gradle = APP / "android" / "app" / "build.gradle.kts"
    gradle_before = sha_file(gradle)
    result["preState"] = {"assetsBeforeOverlay": pre_assets, "buildGradleSha256Before": gradle_before,
                          "pubspecVersionLine": [ln.strip() for ln in (APP / "pubspec.yaml").read_text(encoding="utf-8").splitlines() if ln.strip().startswith("version:")][0],
                          "existingBuildDir": (APP / "build").exists()}
    # ---- B. one-line debug identity overlay ----
    text = gradle.read_text(encoding="utf-8")
    old = 'applicationId = "com.pipocket.pipoc"'
    new = 'applicationId = "com.pipocket.pipoc.ds5precheck"'
    if old not in text:
        problems.append("applicationId line not found for overlay")
    patched = text.replace(old, new, 1)
    gradle.write_bytes(patched.encode("utf-8"))  # LF preserved
    gradle_after = sha_file(gradle)
    result["identityOverlay"] = {"path": str(gradle), "change": "debug applicationId base -> com.pipocket.pipoc.ds5precheck (debug suffix .debug remains)",
                                 "beforeSha256": gradle_before, "afterSha256": gradle_after,
                                 "expectedPackage": "com.pipocket.pipoc.ds5precheck.debug",
                                 "sourceBytesChanged": len(patched.encode()) - len(text.encode())}
    # ---- B2. synthetic non-secret key.properties so Gradle can configure the unused release block ----
    keyprops = APP / "android" / "key.properties"
    if not keyprops.exists():
        placeholders = (
            "storePassword=ds5-placeholder-not-a-secret\n"
            "keyPassword=ds5-placeholder-not-a-secret\n"
            "keyAlias=ds5-placeholder\n"
            "storeFile=ds5-placeholder-keystore.jks\n"
        )
        keyprops.write_bytes(placeholders.encode("utf-8"))
    result["syntheticReleasePlaceholders"] = {
        "path": str(keyprops), "sha256": sha_file(keyprops),
        "note": "synthetic non-secret placeholders; release build not executed; real keystore not copied or read; debug build uses Gradle standard debug signing",
        "keys": ["storePassword", "keyPassword", "keyAlias", "storeFile"],
    }
    # ---- C. overlay asset17 ----
    overlayed = {}
    shutil.copyfile(REPACK / "pi.tgz", assets_dir / "pi.tgz")
    shutil.copyfile(REPACK / "engine_manifest.json", assets_dir / "engine_manifest.json")
    for name in ["pi.tgz", "engine_manifest.json"]:
        p = assets_dir / name
        overlayed[name] = {"sha256": sha_file(p), "bytes": p.stat().st_size}
    result["assetOverlay"] = {"pi.tgz": overlayed["pi.tgz"], "engine_manifest.json": overlayed["engine_manifest.json"],
                              "npm.tgzUnchanged": sha_file(assets_dir / "npm.tgz"),
                              "lensUnchanged": sha_file(assets_dir / "lens-assets.tgz")}
    if overlayed["pi.tgz"]["sha256"] != json.loads((EV / "REPACK.json").read_text(encoding="utf-8"))["asset17"]["sha256"]:
        problems.append("asset17 pi.tgz hash mismatch at overlay")
    # ---- D. pub get (offline, lockfile enforced) ----
    pubget = run_op("flutter-pub-get-offline", [FLUTTER, "pub", "get", "--offline", "--enforce-lockfile"],
                    cwd=str(APP), timeout=900)
    result["pubGet"] = {"exit": pubget["exit"], "stdoutLog": pubget["stdoutLog"], "stderrLog": pubget["stderrLog"]}
    if pubget["exit"] != 0:
        problems.append("flutter pub get exit %d" % pubget["exit"])
    # ---- E. dart analyze ----
    analyze = run_op("dart-analyze", [DART, "analyze"], cwd=str(APP), timeout=900)
    analyze_out = Path(analyze["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    result["analyze"] = {"argv": [DART, "analyze"], "cwd": str(APP), "exit": analyze["exit"],
                         "noIssuesFound": "No issues found" in analyze_out,
                         "stdoutTail": analyze_out[-400:], "stdoutLog": analyze["stdoutLog"]}
    if analyze["exit"] != 0 or "No issues found" not in analyze_out:
        problems.append("dart analyze not clean")
    # ---- F. build ----
    build_argv = [FLUTTER, "build", "apk", "--debug", "--target-platform", "android-arm64", "--no-pub"]
    started = now_iso()
    t0 = time.time()
    build = run_op("flutter-build-precheck-debug", build_argv, cwd=str(APP), timeout=2400)
    stdout_build = Path(build["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
    apk = APP / "build" / "app" / "outputs" / "flutter-apk" / "app-debug.apk"
    artifact_dir = WORK / "precheck" / "artifact"
    artifact_dir.mkdir(parents=True, exist_ok=True)
    target = artifact_dir / "pipocket-engine17-ds5precheck-debug.apk"
    built_ok = build["exit"] == 0 and "Built build" in stdout_build and apk.is_file()
    result["build"] = {"argv": build_argv, "cwd": str(APP), "exit": build["exit"],
                       "durationSeconds": build["durationSeconds"], "builtMessageFound": "Built build" in stdout_build,
                       "apkPath": str(apk), "apkExists": apk.is_file(),
                       "stdoutLog": build["stdoutLog"], "stderrLog": build["stderrLog"],
                       "stdoutTail": stdout_build[-600:],
                       "builtMessageLines": [ln for ln in stdout_build.splitlines() if "Built build" in ln]}
    if not built_ok:
        problems.append("flutter build did not produce Built build artifact")
    if built_ok:
        shutil.copyfile(apk, target)
        apk_sha = sha_file(target)
        result["artifact"] = {"path": str(target), "sha256": apk_sha, "bytes": target.stat().st_size,
                              "sourceApkSha256": sha_file(apk),
                              "sourceApkEqualsCopy": sha_file(apk) == apk_sha}
        # ---- G. verify internals ----
        assets = {}
        with zipfile.ZipFile(target) as z:
            zip_test = z.testzip()
            names = z.namelist()
            for name in ["pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz", "lens-assets-manifest.json"]:
                member = "assets/flutter_assets/assets/engine/" + name
                matches = [n for n in names if n == member]
                if len(matches) != 1:
                    problems.append("APK asset member missing/duplicated: " + member)
                    continue
                data = z.read(member)
                expected = (assets_dir / name).read_bytes()
                assets[name] = {"sha256": sha_bytes(data), "bytes": len(data),
                                "matchesSource": data == expected,
                                "sourceSha256": sha_bytes(expected)}
                if data != expected:
                    problems.append("APK asset differs from source: " + name)
            natives = sorted({m.split("/")[-1] for m in names if m.startswith("lib/")})
            lib_dirs = sorted({m.split("/")[1] for m in names if m.startswith("lib/")})
            abi_files = [m for m in names if m.startswith("lib/")]
            result["apkInternals"] = {
                "zipTest": "clean" if zip_test is None else "BAD:" + str(zip_test),
                "memberCount": len(names),
                "natives": natives,
                "abiDirs": lib_dirs,
                "nativeMemberCount": len(abi_files),
                "assets": assets,
                "manifestLicenseEntryPresent": any("NOTICE" in n for n in names),
            }
        # signature (debug cert) + badging
        os.environ.update({"JAVA_HOME": JAVA_HOME})
        badging = run_op("aapt-dump-badging", [AAPT, "dump", "badging", str(target)], timeout=300)
        badging_out = Path(badging["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
        sig = run_op("apksigner-verify", [APKSIGNER, "verify", "--verbose", "--print-certs", str(target)], timeout=300)
        sig_out = Path(sig["stdoutLog"]).read_text(encoding="utf-8", errors="replace")
        version_code = None
        version_name = None
        import re
        m = re.search(r"versionCode='(\d+)' versionName='([^']+)'", badging_out)
        if m:
            version_code, version_name = int(m.group(1)), m.group(2)
        package_name = None
        pm = re.search(r"package: name='([^']+)'", badging_out)
        if pm:
            package_name = pm.group(1)
        result["apkIdentity"] = {
            "packageName": package_name,
            "expectedPackage": "com.pipocket.pipoc.ds5precheck.debug",
            "versionCode": version_code, "versionName": version_name,
            "abiBadging": [ln for ln in badging_out.splitlines() if ln.startswith("native-code")],
            "signatureVerifyExit": sig["exit"],
            "signerLines": [ln for ln in sig_out.splitlines() if "Signer" in ln or "certificate" in ln.lower()][:6],
            "signatureVerifyStdoutLog": sig["stdoutLog"],
            "badgingLog": badging["stdoutLog"],
        }
        if package_name != "com.pipocket.pipoc.ds5precheck.debug":
            problems.append("built package name mismatch: %r" % package_name)
        if sig["exit"] != 0:
            problems.append("apksigner verify exit %d" % sig["exit"])
        if not result["apkInternals"]["abiDirs"] == ["arm64-v8a"]:
            problems.append("unexpected ABI dirs: %r" % result["apkInternals"]["abiDirs"])
        if version_code is not None and version_code != 253:
            problems.append("versionCode %r != 253 (source pubspec)" % version_code)
        result["artifact"]["zipTest"] = result["apkInternals"]["zipTest"]
        result["artifact"]["packageName"] = package_name
        result["artifact"]["versionCode"] = version_code
        result["artifact"]["versionName"] = version_name
        result["artifact"]["engineAssetVersion"] = 17
    result["problems"] = problems
    result["verdict"] = "PASS" if not problems else "FAIL"
    (EV / "PRECHECK-BUILD.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": result["verdict"],
                      "pubGet": result["pubGet"]["exit"],
                      "analyze": {k: result["analyze"][k] for k in ("exit", "noIssuesFound")},
                      "build": {k: result["build"][k] for k in ("exit", "durationSeconds", "builtMessageFound")},
                      "artifact": result.get("artifact"),
                      "identity": {k: result.get("apkIdentity", {}).get(k) for k in ("packageName", "versionCode", "versionName", "signatureVerifyExit")},
                      "internals": ({k: result["apkInternals"][k] for k in ("zipTest", "memberCount", "abiDirs", "natives")} if "apkInternals" in result else None),
                      "problems": problems}, ensure_ascii=False, indent=2))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
