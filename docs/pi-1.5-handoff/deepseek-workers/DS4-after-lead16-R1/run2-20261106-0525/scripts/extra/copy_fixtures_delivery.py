
from pathlib import Path
import hashlib, json, shutil
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
sha = lambda b: hashlib.sha256(b).hexdigest()
src = ROOT / "checks/fixtures/schema-registry"
dst = DELIVERY / "checks/fixtures/schema-registry"
dst.mkdir(parents=True, exist_ok=True)
copied = {}
for p in sorted(src.glob("*.json")):
    shutil.copyfile(p, dst / p.name)
    copied[p.name] = sha((dst / p.name).read_bytes())
print(json.dumps({"copied": copied}, indent=1))
