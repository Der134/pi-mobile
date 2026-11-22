import hashlib
import json
import subprocess
from pathlib import Path

pkg = "com.pipocket.pipoc.leadinspect973396fcfbcb.debug"
expected = "7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9"
adb = "D:/Android/sdk/platform-tools/adb.exe"
serial = "02888C1205441540"
out = Path(__file__).resolve().parent / "device-evidence/remove-own-probe.json"
commands = []

def run(args):
    argv = [adb, "-s", serial, *args]
    r = subprocess.run(argv, capture_output=True, timeout=60)
    commands.append({"argv": argv, "exit": r.returncode, "stdout": r.stdout.decode("utf-8", errors="replace"), "stderr": r.stderr.decode("utf-8", errors="replace")})
    assert r.returncode == 0, commands[-1]
    return r.stdout.decode("utf-8", errors="replace")

owner = json.loads(run(["shell", "run-as", pkg, "cat", "files/leader-ui-owner.json"]))
assert owner["package"] == pkg and owner["apkSha256"] == expected and owner["owner"] == "leader-ds56-direct"
install = json.loads(Path("D:/PiAndroidTemp/workspaces/lead-tablet-collection-20261106-b/focused-collection.json").read_text(encoding="utf-8"))
assert install["installedApk"]["sha256"] == expected and install["package"] == pkg
assert "Success" in run(["uninstall", pkg])
remaining = run(["shell", "pm", "list", "packages", pkg])
assert "package:" + pkg not in remaining.splitlines()
out.write_text(json.dumps({"owner": owner, "commands": commands, "packageAbsent": True, "formalPackageTouched": False}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"packageAbsent": True, "evidence": str(out)}))
