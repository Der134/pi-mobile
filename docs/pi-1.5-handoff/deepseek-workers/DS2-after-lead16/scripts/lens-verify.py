
import hashlib, json, os, struct, tarfile, io

SRC = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/src"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/LENS-VERIFY.json"
TGZ = os.path.join(SRC, "app/assets/engine/lens-assets.tgz")
MANIFEST = os.path.join(SRC, "app/assets/engine/lens-assets-manifest.json")
NATIVE = os.path.join(SRC, "app/android/app/src/main/jniLibs/arm64-v8a/libast_grep.so")

def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


res = {}
res["tgz"] = {"path": TGZ, "bytes": os.path.getsize(TGZ), "sha256": sha256_file(TGZ)}
res["manifest"] = {"path": MANIFEST, "bytes": os.path.getsize(MANIFEST), "sha256": sha256_file(MANIFEST)}
m = json.load(open(MANIFEST, encoding="utf-8"))
files = m.get("files") or {}
res["manifestFields"] = {k: m.get(k) for k in ("version", "piLensVersion", "archiveSha256", "nativeSha256")}
res["manifestFileCount"] = len(files)
res["manifestFilesSample"] = dict(list(files.items())[:5])
res["native"] = {"path": NATIVE, "bytes": os.path.getsize(NATIVE), "sha256": sha256_file(NATIVE)}

with open(NATIVE, "rb") as f:
    hdr = f.read(64)
ei_class = hdr[4]; ei_data = hdr[5]
e_type = struct.unpack("<H", hdr[16:18])[0]
e_machine = struct.unpack("<H", hdr[18:20])[0]
e_version = struct.unpack("<I", hdr[20:24])[0]
res["elf"] = {"class": ei_class, "data": ei_data, "type": e_type, "machine": e_machine,
              "machineName": {183: "AArch64", 62: "x86-64", 40: "ARM"}.get(e_machine),
              "osabi": hdr[7], "phoff": struct.unpack("<Q", hdr[32:40])[0], "shoff": struct.unpack("<Q", hdr[40:48])[0]}


with open(NATIVE, "rb") as f:
    blob = f.read()
needles = [b"ast-grep", b"0.51.0", b"rustc", b"cargo", b"GNU", b"BuildID", b"tree-sitter"]
hits = {}
for n in needles:
    idxs = []
    start = 0
    while len(idxs) < 6:
        i = blob.find(n, start)
        if i < 0: break
        idxs.append(i)
        start = i + 1
    hits[n.decode()] = [blob[max(0,i-40):i+80].decode("latin1") for i in idxs[:4]]
res["stringHits"] = hits

exdir = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/lens"
tf = tarfile.open(TGZ, "r:gz")
members = tf.getmembers()
res["tgzMemberCount"] = len(members)
dirs = [x for x in members if x.isdir()]
regular = [x for x in members if x.isfile()]
links = [x for x in members if x.issym() or x.islnk()]
res["tgzShape"] = {"dirs": len(dirs), "files": len(regular), "links": len(links),
                   "totalUncompressed": sum(x.size for x in regular)}
res["tgzTopLevel"] = sorted({x.name.split("/")[0] for x in members})
tf.extractall(exdir, filter="data")


missing = []; mismatch = []; extra = []
fileset = set(files)
for rel, want in files.items():
    p = os.path.join(exdir, rel.replace("/", os.sep))
    if not os.path.isfile(p):
        missing.append(rel); continue
    if sha256_file(p) != want:
        mismatch.append(rel)
for root, dnames, fnames in os.walk(exdir):
    for fn in fnames:
        p = os.path.join(root, fn)
        rel = os.path.relpath(p, exdir).replace("\\", "/")
        if rel not in fileset:
            extra.append(rel)
res["verify"] = {"missing": missing[:20], "missingCount": len(missing),
                 "hashMismatch": mismatch[:20], "hashMismatchCount": len(mismatch),
                 "extraFiles": extra[:20], "extraCount": len(extra)}
res["ok"] = (res["tgz"]["sha256"] == m.get("archiveSha256") and
             res["native"]["sha256"] == m.get("nativeSha256") and
             not missing and not mismatch and not extra)

for rel in ["pipocket-lens-assets/npm/node_modules/pi-lens/package.json",
            "pipocket-lens-assets/npm/node_modules/pi-lens/dist/index.js",
            "pipocket-lens-assets/tools/node_modules/typescript/lib/tsserver.js",
            "pipocket-lens-assets/.installed"]:
    p = os.path.join(exdir, rel.replace("/", os.sep))
    if os.path.isfile(p):
        b = open(p, "rb").read()
        res.setdefault("keyFiles", {})[rel] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
            "head": b[:300].decode("utf-8", "replace") if len(b) < 100000 else None}

json.dump(res, open(OUT, "w", encoding="utf-8"), indent=2)
print(json.dumps({k: res[k] for k in ("tgz","manifestFields","manifestFileCount","native","elf","tgzMemberCount","tgzShape","tgzTopLevel","verify","ok")}, indent=1))
