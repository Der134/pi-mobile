#!/usr/bin/env python
"""P7-2: front-ground Flutter debug APK build from the isolated mirror.

Environment (FACT from FINAL16 BUILD.json / build-debug-v2.py): scoped LOCALAPPDATA
avoids the stale AndroidStudio .home pointer; explicit JDK22 / SDK / PUB_CACHE /
GRADLE_USER_HOME; TEMP/TMP/TMPDIR stay inside this DS2 task root.

Acceptance: pub get exit 0, flutter build exit 0 AND stdout contains "Built build";
the produced app-debug.apk is copied to work/candidate-apk/ and hash-verified.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
MIRROR = os.path.join(ROOT, "work", "build-mirror", "app")
FLUTTER = r"F:\flutter-sdk\bin\flutter.bat"
OUT = os.path.join(ROOT, "checks", "P7-build.json")
LOGS = os.path.join(ROOT, "logs")
CAND = os.path.join(ROOT, "work", "candidate-apk")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    os.makedirs(LOGS, exist_ok=True)
    os.makedirs(CAND, exist_ok=True)
    local = os.path.join(ROOT, "work", "build-localappdata")
    temp = os.path.join(ROOT, "work", "build-temp")
    os.makedirs(local, exist_ok=True)
    os.makedirs(temp, exist_ok=True)
    env = {k: v for k, v in os.environ.items()
           if not any(s in k.upper() for s in ["TOKEN", "SECRET", "API_KEY", "CREDENTIAL"])}
    env.update({
        "JAVA_HOME": "C:/Program Files/Java/jdk-22",
        "ANDROID_HOME": "D:/Android/sdk",
        "ANDROID_SDK_ROOT": "D:/Android/sdk",
        "GRADLE_USER_HOME": "F:/Gradle",
        "LOCALAPPDATA": local,
        "PUB_CACHE": "C:/Users/12648/AppData/Local/Pub/Cache",
        "TEMP": temp, "TMP": temp, "TMPDIR": temp,
        "DART_SUPPRESS_ANALYTICS": "true",
        "FLUTTER_SUPPRESS_ANALYTICS": "true",
        "CI": "true",
    })
    out_p = os.path.join(LOGS, "P7-pub-get.stdout.txt")
    err_p = os.path.join(LOGS, "P7-pub-get.stderr.txt")
    t0 = time.monotonic()
    with open(out_p, "wb") as fo, open(err_p, "wb") as fe:
        pub = subprocess.run([FLUTTER, "pub", "get", "--offline"], cwd=MIRROR,
                             env=env, stdin=subprocess.DEVNULL, stdout=fo,
                             stderr=fe, timeout=1800)
    build_out = os.path.join(LOGS, "P7-build.stdout.txt")
    build_err = os.path.join(LOGS, "P7-build.stderr.txt")
    build = None
    built_message = False
    if pub.returncode == 0:
        t1 = time.monotonic()
        with open(build_out, "wb") as fo, open(build_err, "wb") as fe:
            build = subprocess.run(
                [FLUTTER, "build", "apk", "--debug",
                 "--target-platform", "android-arm64", "--no-pub"],
                cwd=MIRROR, env=env, stdin=subprocess.DEVNULL, stdout=fo,
                stderr=fe, timeout=3600)
        with open(build_out, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        built_message = "Built build" in text
        build_seconds = round(time.monotonic() - t1, 3)
    else:
        build_seconds = None
    result = {
        "cwd": MIRROR,
        "env": {k: v for k, v in env.items() if k in (
            "JAVA_HOME", "ANDROID_HOME", "ANDROID_SDK_ROOT", "GRADLE_USER_HOME",
            "LOCALAPPDATA", "PUB_CACHE", "TEMP", "TMP", "TMPDIR")},
        "pubGet": {"exit": pub.returncode, "stdoutPath": os.path.relpath(out_p, ROOT),
                   "stderrPath": os.path.relpath(err_p, ROOT)},
        "build": None if build is None else {
            "exit": build.returncode,
            "stdoutPath": os.path.relpath(build_out, ROOT),
            "stderrPath": os.path.relpath(build_err, ROOT),
            "builtMessageFound": built_message,
            "durationSec": build_seconds,
        },
        "durationSecTotal": round(time.monotonic() - t0, 3),
    }
    apk_src = os.path.join(MIRROR, "build", "app", "outputs", "flutter-apk", "app-debug.apk")
    ok = (pub.returncode == 0 and build is not None and build.returncode == 0
          and built_message and os.path.isfile(apk_src))
    if ok:
        target = os.path.join(CAND, "pipocket-ds2r4-debug.apk")
        shutil.copyfile(apk_src, target)
        result["apk"] = {
            "mirrorPath": apk_src, "deliveryPath": target,
            "bytes": os.path.getsize(target),
            "sha256": sha256_file(target),
            "mirrorSha256": sha256_file(apk_src),
            "copyMatches": sha256_file(apk_src) == sha256_file(target),
        }
        ok = result["apk"]["copyMatches"]
    result["ok"] = ok
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({
        "result": OUT,
        "pubGetExit": pub.returncode,
        "buildExit": None if build is None else build.returncode,
        "builtMessageFound": built_message,
        "durationSec": result.get("build", {}).get("durationSec") if result.get("build") else None,
        "apk": result.get("apk"),
        "ok": ok,
    }, ensure_ascii=False, indent=2))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
