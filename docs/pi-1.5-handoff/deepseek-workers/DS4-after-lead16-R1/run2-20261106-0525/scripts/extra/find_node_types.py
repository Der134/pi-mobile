
from pathlib import Path
import json, os
cands = [
    r"F:\workspace\pi-mobile\node_modules\@types\node\index.d.ts",
    r"F:\workspace\pi-mobile\pipocket\node_modules\@types\node\index.d.ts",
    r"F:\Pi\node_modules\@types\node\index.d.ts",
    r"D:\Programs\cursor\resources\app\extensions\node_modules\@types\node\index.d.ts",
    r"D:\Programs\nodejs\node_modules\@types\node\index.d.ts",
    r"C:\Users\12648\AppData\Roaming\npm\node_modules\@types\node\index.d.ts",
    r"D:\Programs\DeepSeek Harness\resources\app.asar.unpacked\node_modules\@types\node\index.d.ts",
]
found = {}
for c in cands:
    found[c] = os.path.isfile(c)
print(json.dumps(found, indent=1))
# list candidate typescript/@types dirs
for d in [r"D:\Programs\cursor\resources\app\extensions\node_modules",
          r"D:\Programs\cursor\resources\app\extensions\node_modules\@types",
          r"F:\Pi\node_modules",
          r"D:\Programs\nodejs\node_modules\npm\node_modules\@types"]:
    print(d, "exists=", os.path.isdir(d))
    if os.path.isdir(d):
        try:
            print("  entries:", sorted(os.listdir(d))[:40])
        except Exception as e:
            print("  err", e)
