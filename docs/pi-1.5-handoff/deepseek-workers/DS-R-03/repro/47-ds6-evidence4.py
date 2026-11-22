# -*- coding: utf-8 -*-
import os, json, zipfile
D = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS6-after-lead16"
H = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16,"candidate-source.zip")
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f"
res={}
# bounded scan for layout dumps outside FINAL16/tablet
found=[]
skip = os.path.join(H,"lead","direct-closeout-2026-11-06","FINAL16")
for r_,d_,f_ in os.walk(H):
    if r_.startswith(skip): continue
    if any(x in r_ for x in ("node_modules",".git","pipocket")): 
        d_[:] = []; continue
    for fn in f_:
        if not fn.lower().endswith((".json",".txt",".jsonl")): continue
        p=os.path.join(r_,fn)
        try:
            if os.path.getsize(p) > 2_000_000: continue
            t=open(p,encoding="utf-8",errors="ignore").read()
        except OSError: continue
        if '"window-title"' in t:
            found.append({"file":os.path.relpath(p,H).replace("\\","/"),"bytes":os.path.getsize(p)})
res["layoutDumpsOutsideFINAL16"]=found[:20]
res["layoutDumpsOutsideCount"]=len(found)
# archive absence: dumpsys accessibility / uiautomator XML / wm size in tablet archive
hits=[]
for r_,d_,f_ in os.walk(os.path.join(F16,"tablet")):
    for fn in f_:
        p=os.path.join(r_,fn)
        low=fn.lower()
        if "accessib" in low or "uiautomator" in low or "wm-size" in low or "window-displays" in low:
            hits.append(os.path.relpath(p,F16).replace("\\","/"))
        if fn.endswith((".txt",".json",".jsonl",".log")) and os.path.getsize(p)<2_000_000:
            try: t=open(p,encoding="utf-8",errors="ignore").read()
            except OSError: continue
            for key in ("accessibility_enabled","dumpsys accessibility","uiautomator dump","wm size","windowingMode"):
                if key in t: hits.append({"file":os.path.relpath(p,F16).replace("\\","/"),"key":key})
res["tabletArchiveAccessibilityArtifacts"]=hits[:20]
# app accessibility/window customization in source
with zipfile.ZipFile(SRC) as z:
    names=z.namelist()
    ma=[n for n in names if n.endswith("MainActivity.kt")][0]
    t=z.read(ma).decode("utf-8","replace")
    man=[n for n in names if n.endswith("AndroidManifest.xml") and "app/android" in n]
    ml=z.read(man[0]).decode("utf-8","replace") if man else ""
    res["appCustomization"]={"mainActivityHasAccessibility":"Accessibility" in t, "mainActivityHasWindowFlags":("Window" in t or "window" in t), "manifestHasAccessibility":"accessibility" in ml.lower(), "mainActivityFile":ma, "manifestFile": man[0] if man else None}
json.dump(res,open(os.path.join(ROOT,"logs","47-ds6-evidence4.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:5000])
