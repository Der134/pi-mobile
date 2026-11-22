
import os, subprocess
from pathlib import Path
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-R2-20261106-1105")
env = {k: v for k, v in os.environ.items() if not any(t in k.upper() for t in ["API_KEY", "TOKEN", "SECRET", "CREDENTIAL", "PROXY"]) and not k.startswith(("PI_", "PIPOCKET_"))}
env.update(PI_OFFLINE="1", PI_SKIP_VERSION_CHECK="1", NODE_OPTIONS="")
r = subprocess.run(["D:/Programs/nodejs/node.exe", str(ROOT / "probes/module_registry_probe.mjs")], cwd=ROOT,
                   env=env, capture_output=True, text=True, encoding="utf-8", timeout=180)
print("exit=", r.returncode)
print("STDOUT:", r.stdout[-7000:])
print("STDERR:", r.stderr[-4000:])
