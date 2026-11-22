"""Read local CLI bytecode and SDK source only. Never run AndroidCLI or ADB."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import zipfile

OUT = Path(__file__).resolve().parent
JAR = Path("C:/Users/12648/.android/cli/bundles/43dc5c48789c6d01ddf15ccb4e7958b231c1e2e3/main.jar")
JAVAP = "C:/Program Files/Java/jdk-22/bin/javap.exe"
SDK = Path("D:/Android/sdk/sources/android-37.0")
rows = {}
classes = {
    "window-serializer": "com.android.cli.interact.serialization.WindowSerializer",
    "json-serializer": "com.android.cli.interact.serialization.Json",
    "json-flags": "com.android.cli.interact.serialization.Json$Flag",
    "window-proto": "com.android.cli.interact.InteractProto$Window",
    "node-proto": "com.android.cli.interact.InteractProto$UiNode",
    "layout-options": "com.android.cli.ui.commands.LayoutV2",
}
for name, cls in classes.items():
    argv = [JAVAP, "-p", "-c", "-classpath", str(JAR), cls]
    p = subprocess.run(argv, capture_output=True)
    (OUT / (name + ".stdout.txt")).write_bytes(p.stdout)
    (OUT / (name + ".stderr.txt")).write_bytes(p.stderr)
    rows[name] = {"argv": argv, "exit": p.returncode,
                  "stdoutSha256": hashlib.sha256(p.stdout).hexdigest(),
                  "stderrSha256": hashlib.sha256(p.stderr).hexdigest()}
    assert p.returncode == 0
sources = {}
for name, spans in {"android/app/UiAutomation.java": [(173, 188), (326, 423)],
                    "android/app/UiAutomationConnection.java": [(107, 134), (670, 708)]}.items():
    path = SDK / name
    data = path.read_bytes()
    lines = data.decode("utf8").splitlines()
    excerpts = "\n\n".join("\n".join(f"{i}: {lines[i - 1]}" for i in range(first, last + 1))
                             for first, last in spans)
    target = OUT / (path.stem + ".excerpts.txt")
    target.write_text(excerpts, encoding="utf8")
    sources[name] = {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
                     "excerpt": target.name, "spans": spans}
with zipfile.ZipFile(JAR) as z:
    embedded = z.read("tools/vendor/google/android-cli/interact/instrumentation.apk")
result = {"classification": "FACT: local installed CLI bytecode and SDK source only",
          "noDeviceCalls": True, "noAndroidCliExecution": True, "noNewTemporaryRoot": True,
          "environment": {key: os.environ.get(key) for key in ["TEMP", "TMP", "TMPDIR", "PI_ANDROID_WORKSPACE_ROOT"]},
          "jar": {"path": str(JAR), "bytes": JAR.stat().st_size,
                  "sha256": hashlib.sha256(JAR.read_bytes()).hexdigest()},
          "commands": rows, "sdkSources": sources,
          "embeddedInstrumentation": {"member": "tools/vendor/google/android-cli/interact/instrumentation.apk",
                                       "bytes": len(embedded), "sha256": hashlib.sha256(embedded).hexdigest()},
          "versionBoundary": "SDK source is Android 37.0, not the tablet's actual Android 36 OEM implementation; this cannot prove exit-137 root cause"}
(OUT / "RESULT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf8")
print(json.dumps({"pass": True, "jarSha256": result["jar"]["sha256"], "staticCommands": len(rows)}))
