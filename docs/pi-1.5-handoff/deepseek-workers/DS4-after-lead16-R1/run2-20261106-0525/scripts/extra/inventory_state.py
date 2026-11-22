
from pathlib import Path
import json, os
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
print("=== DELIVERY tree ===")
files = sorted(p for p in DELIVERY.rglob("*") if p.is_file())
print("FILE_COUNT", len(files))
for p in files:
    print(p.relative_to(DELIVERY).as_posix(), p.stat().st_size)
print("\n=== ROOT/checks ===")
for p in sorted((ROOT / "checks").rglob("*")):
    if p.is_file():
        print("checks/" + p.relative_to(ROOT / "checks").as_posix(), p.stat().st_size)
print("\n=== ROOT/scripts ===")
for p in sorted((ROOT / "scripts").glob("*")):
    print("scripts/" + p.name, p.stat().st_size)
