# -*- coding: utf-8 -*-
import os, json, hashlib, zipfile
ROOT = r"D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc"
D5 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16"
F16 = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16"
SRC = os.path.join(F16,"candidate-source.zip")
def sha(b): return hashlib.sha256(b).hexdigest()
res={}
# recompute source manifest per documented rule: sorted lines 'relpath<TAB>sha256<TAB>bytes<TAB>octal-mode'
with zipfile.ZipFile(SRC) as z:
    lines=[]
    for info in z.infolist():
        if info.is_dir(): continue
        data=z.read(info.filename)
        mode=(info.external_attr >> 16) & 0o777
        lines.append("%s\t%s\t%d\t%o" % (info.filename, hashlib.sha256(data).hexdigest(), len(data), mode))
    text="\n".join(sorted(lines))
    res["manifestComputed"]={"entries":len(lines),"sha256":hashlib.sha256(text.encode("utf-8")).hexdigest(),"expected":"e9d63fc9b508f0d763c89a6e22c1d65c919d999b1c7ffa84bad8cf25acd9a51c"}
# DS4 source patch evidence after hashes
sp=json.load(open(os.path.join(D5,"checks","DS4-SOURCE-PATCH.json"),encoding="utf-8"))
res["ds4SourcePatchKeys"]=list(sp.keys())
res["ds4SourcePatch"]={k:sp.get(k) for k in sp.keys() if k not in ("problems",)}
# asset tree evidence npm reference
at=json.load(open(os.path.join(D5,"checks","ASSET-TREE-VERIFY.json"),encoding="utf-8"))
res["assetTree"]={"pi":at.get("pi"),"npm":at.get("npm"),"verdict":at.get("verdict")}
# changed files + delivery validation record
res["changedFiles"]=json.load(open(os.path.join(D5,"CHANGED_FILES.json"),encoding="utf-8"))
res["deliveryValidation"]=json.load(open(os.path.join(D5,"DELIVERY-VALIDATION.json"),encoding="utf-8"))
json.dump(res,open(os.path.join(ROOT,"logs","58-ds5-extras.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
print(json.dumps(res,ensure_ascii=False,indent=1)[:7000])
