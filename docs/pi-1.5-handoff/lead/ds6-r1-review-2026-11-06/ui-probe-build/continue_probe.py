"""Continue the same owned build after the recorded Android directory failure."""
import json
import os
import subprocess
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent


def main():
    result = json.loads((OUT / "RESULT.json").read_text(encoding="utf-8"))
    task = Path(result["taskRoot"])
    assert task.resolve().parent == Path("D:/PiAndroidTemp/workspaces").resolve()
    env = {k: v for k, v in os.environ.items() if not any(x in k.upper() for x in ("TOKEN", "SECRET", "API_KEY", "CREDENTIAL", "PASSWORD"))}
    env.update(result["environment"])
    env.update({"JAVA_HOME": "C:/Program Files/Java/jdk-22", "ANDROID_HOME": "D:/Android/sdk", "ANDROID_SDK_ROOT": "D:/Android/sdk", "ANDROID_SDK_HOME": str(task / "android-user"), "DART_SUPPRESS_ANALYTICS": "true", "GRADLE_OPTS": "-Dorg.gradle.daemon=false"})
    for name in ("ANDROID_USER_HOME", "LOCALAPPDATA"):
        Path(env[name]).mkdir(parents=True, exist_ok=True)
    app = task / "source/app"
    start = time.time()
    argv = [str(app / "android/gradlew.bat"), "help", "--stacktrace", "--offline", "--no-daemon"]
    with (OUT / "logs/gradle-stacktrace.stdout.txt").open("wb") as so, (OUT / "logs/gradle-stacktrace.stderr.txt").open("wb") as se:
        proc = subprocess.run(argv, cwd=app / "android", env=env, stdout=so, stderr=se, timeout=300)
    record = {"name": "gradle-stacktrace", "argv": argv, "cwd": str(app / "android"), "exit": proc.returncode, "durationSeconds": time.time() - start, "onlyChange": "created the already-declared owned Android user/localappdata directories before retry"}
    result["commands"].append(record)
    (OUT / "RESULT.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(record), flush=True)


if __name__ == "__main__":
    main()
