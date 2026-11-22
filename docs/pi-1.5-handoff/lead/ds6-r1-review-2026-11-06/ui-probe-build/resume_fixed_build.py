"""Resume the same owned build with the diagnosed Android preference environment fix."""
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
SDK = Path("D:/Android/sdk")


def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def main():
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    task = Path(result["taskRoot"])
    assert task.resolve().parent == Path("D:/PiAndroidTemp/workspaces").resolve()
    app = task / "source/app"
    env = {k: v for k, v in os.environ.items() if not any(x in k.upper() for x in ("TOKEN", "SECRET", "API_KEY", "CREDENTIAL", "PASSWORD"))}
    env.update(result["environment"])
    env.pop("ANDROID_SDK_HOME", None)
    env.update({"JAVA_HOME": "C:/Program Files/Java/jdk-22", "ANDROID_HOME": str(SDK), "ANDROID_SDK_ROOT": str(SDK), "DART_SUPPRESS_ANALYTICS": "true", "GRADLE_OPTS": "-Dorg.gradle.daemon=false"})
    for name in ("ANDROID_USER_HOME", "LOCALAPPDATA"):
        Path(env[name]).mkdir(parents=True, exist_ok=True)
    result["androidDirectoryFix"] = {"cause": "AndroidLocationsException: SDK_HOME appends .android while USER_HOME is the actual preferences folder; simultaneous same strings conflict", "rawEvidence": "logs/gradle-stacktrace.stderr.txt", "change": "remove only ANDROID_SDK_HOME from the current build child environment; retain owned ANDROID_USER_HOME", "ANDROID_USER_HOME": env["ANDROID_USER_HOME"], "ANDROID_SDK_HOME_present": "ANDROID_SDK_HOME" in env, "globalEnvironmentChanged": False}

    def run(name, argv, timeout):
        started = time.time()
        with (OUT / ("logs/" + name + ".stdout.txt")).open("wb") as so, (OUT / ("logs/" + name + ".stderr.txt")).open("wb") as se:
            proc = subprocess.run(argv, cwd=app, env=env, stdout=so, stderr=se, timeout=timeout)
        record = {"name": name, "argv": argv, "cwd": str(app), "exit": proc.returncode, "durationSeconds": time.time() - started}
        result["commands"].append(record)
        (OUT / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(record), flush=True)
        return proc.returncode

    code = run("build-fixed-env", ["F:/flutter-sdk/bin/flutter.bat", "build", "apk", "--debug", "--target-platform", "android-arm64", "--no-pub"], 2400)
    assert code == 0
    assert "Built build" in (OUT / "logs/build-fixed-env.stdout.txt").read_text(encoding="utf-8")
    apk = app / "build/app/outputs/flutter-apk/app-debug.apk"
    final = OUT / "pipocket-ui-probe-debug.apk"
    shutil.copyfile(apk, final)
    assert sha(apk) == sha(final)
    assets = {}
    with zipfile.ZipFile(final) as z:
        assert z.testzip() is None
        for name in ("pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz", "lens-assets-manifest.json"):
            data = z.read("assets/flutter_assets/assets/engine/" + name)
            assert data == (app / "assets/engine" / name).read_bytes()
            assets[name] = hashlib.sha256(data).hexdigest()
        kernel = z.read("assets/flutter_assets/kernel_blob.bin")
        kernel_path = app / "build/app/intermediates/flutter/debug/flutter_assets/kernel_blob.bin"
        assert kernel == kernel_path.read_bytes()
        assert sorted({n.split('/')[1] for n in z.namelist() if n.startswith('lib/')}) == ["arm64-v8a"]
    lib_binding = json.loads((OUT / "SOURCE-LIB-BINDING.json").read_text())
    for name, identities in lib_binding["files"].items():
        assert sha(task / "source" / name) == identities["zipSha256"]
    assert run("badging", [str(SDK / "build-tools/36.0.0/aapt.exe"), "dump", "badging", str(final)], 60) == 0
    assert "package: name='" + result["package"] + "'" in (OUT / "logs/badging.stdout.txt").read_text(encoding="utf-8")
    assert run("signature", [str(SDK / "build-tools/36.0.0/apksigner.bat"), "verify", "--verbose", "--print-certs", str(final)], 60) == 0
    certs = re.findall(r"certificate SHA-256 digest: ([0-9a-fA-F]+)", (OUT / "logs/signature.stdout.txt").read_text(encoding="utf-8"))
    assert certs
    result.update({"pass": True, "apk": str(final), "apkSha256": sha(final), "apkBytes": final.stat().st_size, "sourceApp": str(app), "sourceLibMembersUnchanged": lib_binding["members"], "kernelMatchesBuiltOutput": True, "kernelSha256": hashlib.sha256(kernel).hexdigest(), "assets": assets, "assetsMatchSource": True, "zipClean": True, "certificateSha256": certs})
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
