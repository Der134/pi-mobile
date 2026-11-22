
from pathlib import Path
import os
ROOT = Path(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510")
DELIVERY = Path(r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1\run2-20261106-0525")
for d in ["checks/logs", "checks/fixtures/schema-registry", "logs"]:
    (DELIVERY / d).mkdir(parents=True, exist_ok=True)
    print("mkdir", DELIVERY / d)
