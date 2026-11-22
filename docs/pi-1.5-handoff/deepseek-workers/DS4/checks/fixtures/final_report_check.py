import json, os, re
D = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS4"
p5d = json.load(open(os.path.join(D, "checks", "P5d-logic.json"), encoding="utf-8"))
cr = p5d["cleanRun"]
print("logic:", cr["exit"], cr["dartFileBanners"], cr["summaryLines"][-1], "allPassed=", cr["allPassed"], cr["seconds"], "s")
print("first-run note:", p5d["firstInvocation"]["result"])
feat = json.load(open(os.path.join(D, "FEATURES.json"), encoding="utf-8"))
print("features pass:", feat["pass"], "packages:", list(feat["packages"].keys()))
f44 = json.load(open(os.path.join(D, "FIELDS-44.json"), encoding="utf-8"))
print("fields44 rows:", len(f44["rows"]), "ds4 pass:", f44["ds4Verification"]["pass"])
oi = json.load(open(os.path.join(D, "OPEN-ITEMS.json"), encoding="utf-8"))
print("open items:", len(oi["items"]))
rep = open(os.path.join(D, "REPORT.md"), encoding="utf-8").read()
print("placeholders left:", rep.count("PLACEHOLDER"))
print("report chars:", len(rep))
man = json.load(open(os.path.join(D, "SHA256.json"), encoding="utf-8"))
print("manifest files:", len(man["files"]))
ch = json.load(open(os.path.join(D, "CHANGED_FILES.json"), encoding="utf-8"))
print("changed files:", len(ch["deliveryFiles"]), "pipocket touched:", ch["sharedRepositories"]["pipocket"]["touchedByDS4"])
