# -*- coding: utf-8 -*-
import os, json, hashlib, zipfile, re
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16, "candidate-source.zip")
APK = os.path.join(F16, "pipocket-engine16-lead-debug.apk")
W = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers"
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda: f.read(1<<20), b""): h.update(b)
    return h.hexdigest()
res = {}
# 1. fixed inputs
res["zip"] = {"bytes": os.path.getsize(SRC), "sha256": sha(SRC)}
if os.path.isfile(APK):
    res["apk"] = {"bytes": os.path.getsize(APK), "sha256": sha(APK)}
    try:
        with zipfile.ZipFile(APK) as zf:
            names = zf.namelist()
            res["apk"]["members"] = len(names)
            res["apk"]["testzip"] = zf.testzip() or "OK"
            assets = [n for n in names if n.startswith("assets/engine/") or "/engine/" in n]
            res["apk"]["engineLikeMembers"] = assets[:20]
            # compare engine assets with source zip
            with zipfile.ZipFile(SRC) as sz:
                src_names = set(sz.namelist())
                cmp = []
                for n in assets:
                    if n in src_names and not n.endswith("/"):
                        h1 = hashlib.sha256(zf.read(n)).hexdigest()
                        h2 = hashlib.sha256(sz.read(n)).hexdigest()
                        cmp.append({"member": n, "apkSha": h1, "srcSha": h2, "equal": h1==h2})
                res["apk"]["engineAssetCompare"] = cmp
    except Exception as e:
        res["apk"]["error"] = repr(e)
    ib = os.path.join(F16, "tablet", "installed-base.apk")
    res["installedBaseApk"] = {"exists": os.path.isfile(ib), "sha256": sha(ib) if os.path.isfile(ib) else None}
    apj = os.path.join(F16, "APK.json")
    if os.path.isfile(apj):
        j = json.load(open(apj, encoding="utf-8"))
        res["apkJson"] = {k: j.get(k) for k in ("versionName","versionCode","package","sha256","bytes","assetVersion")}
# 2. device-state md5
ds = json.load(open(os.path.join(D,"checks/DEVICE-STATE.json"), encoding="utf-8"))
res["deviceSamples"] = [{"i": s["sampleIndex"], "md5": s["stdoutMd5"], "recomputedMd5": hashlib.md5(s["stdout"].encode()).hexdigest(), "tabletPresent": s["tabletPresent"], "devices": len(s["deviceLines"])} for s in ds["samples"]]
res["pnp"] = {"usbAdbStdout": ds["usbAdbInterface"]["stdout"], "pnpUsbStdout": ds["pnpUsbDevices"]["stdout"], "emulatorProcess": [l for l in ds["processes"]["stdout"].splitlines() if "emulator.exe" in l]}
# 3. LAYOUT-ANALYSIS + raw FINAL16 dumps
la = json.load(open(os.path.join(D,"checks/LAYOUT-ANALYSIS.json"), encoding="utf-8"))
res["layoutAnalysisKeys"] = list(la.keys())
res["layoutSummary"] = {k: la.get(k) for k in ("step","scope","dumpCount") if k in la}
# inspect structure shallowly
def shallow(o, depth=2):
    if depth==0: return "..."
    if isinstance(o, dict): return {k: shallow(v, depth-1) for k,v in list(o.items())[:12]}
    if isinstance(o, list): return [shallow(v, depth-1) for v in o[:6]]
    return o
res["layoutShallow"] = shallow(la, 2)
# 4. app source evidence from sealed zip
with zipfile.ZipFile(SRC) as sz:
    names = sz.namelist()
    chat = "app/lib/ui/chat.dart"
    if chat in names:
        txt = sz.read(chat).decode("utf-8", "replace").splitlines()
        res["chatSemantics"] = {"lines683_685": txt[682:685], "lines1089_1092": txt[1088:1092], "hasExcludeSemantics": any("ExcludeSemantics" in l for l in txt)}
    ma = [n for n in names if n.endswith("MainActivity.kt")]
    if ma:
        t = sz.read(ma[0]).decode("utf-8","replace").splitlines()
        res["mainActivity"] = {"file": ma[0], "line46": t[45] if len(t)>45 else None, "isFlutterActivity": any("FlutterActivity" in l for l in t)}
# 5. archived dump files referenced
srcs = ["FINAL16/tablet/launch-layout.json","FINAL16/tablet/second-layout.json","FINAL16/tablet/semantics-layout.json",
        "FINAL16/tablet/manual/layout-nav-引擎-pre-a6dac586fe.json","FINAL16/tablet/manual/layout-recover-e7c7d53639.json",
        "FINAL16/tablet/DEBUG-SEMANTICS.json","FINAL16/tablet/manual-state/preparation-latch.json","FINAL16/tablet/manual-state/commands.jsonl"]
base = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06"
res["archivedSources"] = []
for s in srcs:
    p = os.path.join(base, s.split("FINAL16/",1)[1]) if s.startswith("FINAL16/") else os.path.join(base, s)
    p = os.path.join(base, "FINAL16", s.split("FINAL16/",1)[1] if "FINAL16/" in s else s)
    res["archivedSources"].append({"ref": s, "exists": os.path.isfile(p), "bytes": os.path.getsize(p) if os.path.isfile(p) else None, "sha256": sha(p) if os.path.isfile(p) else None})
# 6. R3b dir and f1132e05
R3B = os.path.join(W, "DS3-after-lead16-R3b")
res["r3b"] = {"exists": os.path.isdir(R3B), "tree": []}
if os.path.isdir(R3B):
    for r_,d_,f_ in os.walk(R3B):
        for fn in f_:
            rel = os.path.relpath(os.path.join(r_,fn), R3B).replace("\\","/")
            res["r3b"]["tree"].append(rel)
    tests = {}
    tdir = os.path.join(R3B,"tests")
    if os.path.isdir(tdir):
        for fn in sorted(os.listdir(tdir)):
            p = os.path.join(tdir,fn)
            if os.path.isfile(p): tests[fn]=sha(p)
    res["r3b"]["testsFiles"]=len(tests)
    for label, key in (("plain", None), ("tests_prefix", "tests/")):
        h = {((key+k) if key else k): v for k,v in tests.items()}
        res["r3b"].setdefault("digests",{})[label] = hashlib.sha256(json.dumps(h, sort_keys=True).encode()).hexdigest()
# 7. D temp ds6r1-neg dirs
tmp = "D:/PiAndroidTemp/temp"
res["ds6TempDirs"] = []
if os.path.isdir(tmp):
    for n in sorted(os.listdir(tmp)):
        if n.startswith("ds6r1-neg-"):
            p = os.path.join(tmp,n)
            st = os.stat(p)
            res["ds6TempDirs"].append({"name": n, "mtime": __import__("datetime").datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"), "isDir": os.path.isdir(p), "entries": len(os.listdir(p)) if os.path.isdir(p) else None})
json.dump(res, open(os.path.join(ROOT,"logs","44-ds6-evidence.json"),"w",encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(res, ensure_ascii=False, indent=1)[:9000])
