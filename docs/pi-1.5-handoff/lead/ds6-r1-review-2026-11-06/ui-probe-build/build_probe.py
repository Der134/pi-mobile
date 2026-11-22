"""Build a fresh, uniquely named UI probe without device operations or shared writes."""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import time
import uuid
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = OUT.parents[1]
SOURCE = BASE / "direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
DS5 = BASE.parent / "deepseek-workers/DS5-after-lead16"
FLUTTER = "F:/flutter-sdk/bin/flutter.bat"
DART = "F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe"
SDK = Path("D:/Android/sdk")
JAVA = "C:/Program Files/Java/jdk-22"


def sha(p):
    h = hashlib.sha256()
    with Path(p).open("rb") as f:
        for block in iter(lambda: f.read(1048576), b""):
            h.update(block)
    return h.hexdigest()


def main():
    assert Path(os.environ["TEMP"]).resolve() == Path("D:/PiAndroidTemp/temp").resolve()
    nonce = uuid.uuid4().hex[:12]
    task = Path(os.environ["PI_ANDROID_WORKSPACE_ROOT"]) / ("lead-ui-probe-" + nonce)
    task.mkdir()
    (OUT / "logs").mkdir(exist_ok=True)
    result = {"scope": "UI collection probe only; no final acceptance, no devices", "taskRoot": str(task), "commands": [], "deviceCommands": 0, "retainForParent": True}
    (OUT / "TASK.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    assert sha(SOURCE) == "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
    with zipfile.ZipFile(SOURCE) as z:
        assert z.testzip() is None
        infos = z.infolist()
        assert len(infos) == 622
        for i in infos:
            name = i.filename.replace("\\", "/")
            assert not name.startswith("/") and ".." not in name.split("/") and ":" not in name
            assert not stat.S_ISLNK(i.external_attr >> 16)
        z.extractall(task / "source")
    app = task / "source/app"
    before = {p.relative_to(app).as_posix(): sha(p) for p in (app / "lib").rglob("*") if p.is_file()}
    for file, expected in (("pi-asset17-provisional.tgz", "74b423ee11749049bf69b7cfd92d21929557286077f16f4ac5010b2b1b48b749"), ("engine_manifest-asset17.json", "9e9e4916673cf995227eb972a7b3e86bfd51819b1b586f59a07dc0b638d20e65")):
        path = DS5 / "after-images" / file
        assert sha(path) == expected
        shutil.copyfile(path, app / "assets/engine" / ("pi.tgz" if file.endswith("tgz") else "engine_manifest.json"))
    package = "com.pipocket.pipoc.leadinspect" + nonce
    gradle = app / "android/app/build.gradle.kts"
    b = gradle.read_bytes()
    assert b.count(b'applicationId = "com.pipocket.pipoc"') == 1
    gradle.write_bytes(b.replace(b'applicationId = "com.pipocket.pipoc"', ('applicationId = "' + package + '"').encode(), 1))
    (app / "android/key.properties").write_text("storePassword=probe-placeholder\nkeyPassword=probe-placeholder\nkeyAlias=probe-placeholder\nstoreFile=probe-unused.jks\n", encoding="utf-8")
    (app / "android/local.properties").write_text("sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n", encoding="utf-8")
    # Copy cached distributions/dependencies into the owned tree. Never place Gradle locks in F:/Gradle.
    owned_gradle = task / "gradle"
    for rel in ("wrapper/dists/gradle-9.3.1-all", "caches/modules-2", "caches/9.3.1", "caches/jars-9"):
        src = Path("F:/Gradle") / rel
        if src.is_dir():
            shutil.copytree(src, owned_gradle / rel, ignore=shutil.ignore_patterns("*.lock", "*.lck", "gc.properties"))
    owned_pub = task / "pub-cache"
    for rel in ("hosted", "hosted-hashes"):
        shutil.copytree(Path("C:/Users/12648/AppData/Local/Pub/Cache") / rel, owned_pub / rel)
    env = {k: v for k, v in os.environ.items() if not any(x in k.upper() for x in ("TOKEN", "SECRET", "API_KEY", "CREDENTIAL", "PASSWORD"))}
    env.pop("ANDROID_SDK_HOME", None)
    env.update({"JAVA_HOME": JAVA, "ANDROID_HOME": str(SDK), "ANDROID_SDK_ROOT": str(SDK), "GRADLE_USER_HOME": str(owned_gradle), "PUB_CACHE": str(owned_pub), "ANDROID_USER_HOME": str(task / "android-user"), "LOCALAPPDATA": str(task / "local-appdata"), "DART_SUPPRESS_ANALYTICS": "true", "GRADLE_OPTS": "-Dorg.gradle.daemon=false"})
    result.update({"package": package + ".debug", "environment": {k: env[k] for k in ("TEMP", "TMP", "TMPDIR", "GRADLE_USER_HOME", "PUB_CACHE", "ANDROID_USER_HOME", "LOCALAPPDATA")}})

    def run(name, argv, timeout):
        start = time.time()
        with (OUT / ("logs/" + name + ".stdout.txt")).open("wb") as so, (OUT / ("logs/" + name + ".stderr.txt")).open("wb") as se:
            proc = subprocess.run(argv, cwd=app, env=env, stdout=so, stderr=se, timeout=timeout)
        record = {"name": name, "argv": argv, "cwd": str(app), "exit": proc.returncode, "durationSeconds": time.time() - start}
        result["commands"].append(record)
        (OUT / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(record), flush=True)
        return proc.returncode

    assert run("pub-get", [FLUTTER, "pub", "get", "--offline", "--enforce-lockfile"], 900) == 0
    assert run("analyze", [DART, "analyze"], 900) == 0
    assert "No issues found" in (OUT / "logs/analyze.stdout.txt").read_text(encoding="utf-8")
    build = [FLUTTER, "build", "apk", "--debug", "--target-platform", "android-arm64", "--no-pub"]
    code = run("build", build, 2400)
    if code != 0:
        code = run("build-retry", build, 2400)
    assert code == 0
    built_text = (OUT / ("logs/build" + ("-retry" if len(result["commands"]) == 4 else "") + ".stdout.txt")).read_text(encoding="utf-8")
    assert "Built build" in built_text
    apk = app / "build/app/outputs/flutter-apk/app-debug.apk"
    final = OUT / "pipocket-ui-probe-debug.apk"
    shutil.copyfile(apk, final)
    assert sha(apk) == sha(final)
    with zipfile.ZipFile(final) as z:
        assert z.testzip() is None
        for name in ("pi.tgz", "npm.tgz", "engine_manifest.json", "lens-assets.tgz", "lens-assets-manifest.json"):
            assert z.read("assets/flutter_assets/assets/engine/" + name) == (app / "assets/engine" / name).read_bytes()
        assert z.read("assets/flutter_assets/kernel_blob.bin") == (app / "build/app/intermediates/flutter/debug/flutter_assets/kernel_blob.bin").read_bytes()
        assert sorted({n.split('/')[1] for n in z.namelist() if n.startswith('lib/')}) == ["arm64-v8a"]
    assert before == {p.relative_to(app).as_posix(): sha(p) for p in (app / "lib").rglob("*") if p.is_file()}
    assert run("badging", [str(SDK / "build-tools/36.0.0/aapt.exe"), "dump", "badging", str(final)], 60) == 0
    assert "package: name='" + package + ".debug'" in (OUT / "logs/badging.stdout.txt").read_text(encoding="utf-8")
    assert run("signature", [str(SDK / "build-tools/36.0.0/apksigner.bat"), "verify", "--verbose", "--print-certs", str(final)], 60) == 0
    result.update({"pass": True, "apk": str(final), "apkSha256": sha(final), "apkBytes": final.stat().st_size, "sourceApp": str(app), "sourceLibMembersUnchanged": len(before), "kernelMatchesBuiltOutput": True, "assetsMatchSource": True, "zipClean": True})
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
