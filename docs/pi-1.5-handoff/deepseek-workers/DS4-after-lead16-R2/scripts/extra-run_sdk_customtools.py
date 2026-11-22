
import os, subprocess, shutil, json, time
from pathlib import Path
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R2")
env = {k: v for k, v in os.environ.items() if not any(t in k.upper() for t in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL", "PROXY"]) and not k.startswith(("PI_", "PIPOCKET_"))}
env.update(PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1", NODE_OPTIONS="")
r = subprocess.run(["D:/Programs/nodejs/node.exe", str(ROOT / "probes/sdk_customtools_probe.mjs")], cwd=ROOT,
                   env=env, capture_output=True, text=True, encoding="utf-8", timeout=300)
print("exit=", r.returncode)
print("STDOUT:", r.stdout[-7000:])
print("STDERR:", r.stderr[-4000:])
if r.returncode == 0:
    src = DELIVERY / "checks/SDK-CUSTOMTOOLS.json"
    data = json.loads(src.read_text(encoding="utf-8"))
    print("RESULT pass=", data["pass"], "failures=", data["failures"], "declarations=", len(data["providerContext"]["declarations"]), "identities=", data["identitiesAfter"])
