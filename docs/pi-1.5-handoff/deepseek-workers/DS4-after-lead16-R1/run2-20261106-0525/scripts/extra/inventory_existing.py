
import json, os, time
base = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4-after-lead16-R1"
out = {"base": base, "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "tree": []}
for dirpath, dirnames, filenames in os.walk(base):
    for f in filenames:
        p = os.path.join(dirpath, f)
        st = os.stat(p)
        out["tree"].append({
            "rel": os.path.relpath(p, base).replace("\\", "/"),
            "size": st.st_size,
            "mtime": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(st.st_mtime)),
        })
out["tree"].sort(key=lambda x: x["rel"])
print(json.dumps(out["tree"], ensure_ascii=False, indent=1))
latest = max(out["tree"], key=lambda x: x["mtime"])
print("LATEST", latest["mtime"], latest["rel"])
print("FILE_COUNT", len(out["tree"]))
print("NOW", time.strftime("%Y-%m-%dT%H:%M:%S"))
with open(os.path.join(r"D:\PiAndroidTemp\workspaces\DS4-after-lead16-R1-20261106-0510", "checks", "existing-ds4-r1-tree.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
