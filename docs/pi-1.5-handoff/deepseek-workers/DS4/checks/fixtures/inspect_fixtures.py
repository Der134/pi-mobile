import os, json
T = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923"
fix = os.path.join(T, "fixtures")
for dirpath, dirnames, filenames in os.walk(fix):
    for f in filenames:
        p = os.path.join(dirpath, f)
        if f in ("models.json", "settings.json") or f.endswith(".json") and "pihome" in p:
            print(os.path.relpath(p, fix), os.path.getsize(p))
print("---")
for dirpath, dirnames, filenames in os.walk(fix):
    for f in filenames:
        if f == "models.json":
            p = os.path.join(dirpath, f)
            try:
                d = json.load(open(p, encoding="utf-8"))
            except Exception as e:
                print(p, "ERR", e); continue
            print(os.path.relpath(p, fix), "keys", list(d.keys()))
            prov = (d.get("providers") or {}).get("openai") or {}
            print("  provider keys", list(prov.keys()), "baseUrl=", prov.get("baseUrl"))
            print("  models", [m.get("id") for m in (prov.get("models") or [])])
            print("  overrides", list((prov.get("modelOverrides") or {}).keys()))
