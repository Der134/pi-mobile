import hashlib, json, os, sys, time, zipfile

SRC = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip"
EXPECT_SHA = "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
EXPECT_SIZE = 427334154
OUT = r"C:\Users\12648\AppData\Local\Temp\pi-ds4-20261106-0250-7f3a"
LOG = os.path.join(OUT, "extract-verify.log")
t0 = time.time()

def log(msg):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")

log("STEP1 size check")
size = os.path.getsize(SRC)
log(f"size={size} expect={EXPECT_SIZE} match={size == EXPECT_SIZE}")

log("STEP2 sha256 streaming")
h = hashlib.sha256()
with open(SRC, "rb") as f:
    while True:
        b = f.read(1024 * 1024)
        if not b:
            break
        h.update(b)
sha = h.hexdigest()
log(f"sha256={sha} expect={EXPECT_SHA} match={sha == EXPECT_SHA}")

log("STEP3 zip integrity + member safety")
zf = zipfile.ZipFile(SRC)
bad = zf.testzip()
log(f"testzip_bad_member={bad!r}")
members = zf.infolist()
log(f"member_count={len(members)}")
unsafe = []
dirs = 0
files = 0
links = 0
total_uncompressed = 0
for m in members:
    name = m.filename
    if name.endswith("/"):
        dirs += 1
        continue
    files += 1
    total_uncompressed += m.file_size
    mode = (m.external_attr >> 16) & 0o170000
    if mode == 0o120000:
        links += 1
        unsafe.append({"name": name, "reason": "symlink"})
    n = name.replace("\\", "/")
    if n.startswith("/") or (len(n) > 1 and n[1] == ":"):
        unsafe.append({"name": name, "reason": "absolute"})
    if ".." in n.split("/"):
        unsafe.append({"name": name, "reason": "traversal"})
log(f"files={files} dirs={dirs} links={links} uncompressed_bytes={total_uncompressed} unsafe={len(unsafe)}")
if unsafe:
    log("UNSAFE=" + json.dumps(unsafe[:20], ensure_ascii=False))

log("STEP4 extract")
dst = os.path.join(OUT, "src")
if os.path.isdir(dst):
    log("ERROR: dst exists, abort")
    sys.exit(2)
os.makedirs(dst)
for m in members:
    if m.filename.endswith("/"):
        continue
    zf.extract(m, dst)
zf.close()
extracted = []
for root, dnames, fnames in os.walk(dst):
    for fn in fnames:
        p = os.path.join(root, fn)
        extracted.append(os.path.relpath(p, dst).replace("\\", "/"))
log(f"extracted_file_count={len(extracted)} total_bytes={sum(os.path.getsize(os.path.join(dst, p)) for p in extracted)}")

log("STEP5 manifest")
manifest = {}
for rel in sorted(extracted):
    p = os.path.join(dst, rel)
    hh = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            hh.update(b)
    manifest[rel] = {"sha256": hh.hexdigest(), "size": os.path.getsize(p)}
with open(os.path.join(OUT, "extracted-manifest.json"), "w", encoding="utf-8") as f:
    json.dump({"root": dst, "count": len(manifest), "files": manifest}, f, ensure_ascii=False, indent=1)
log(f"manifest_written count={len(manifest)}")

log("STEP6 inner assets")
inner = {}
for rel in ["app/assets/engine/pi.tgz", "app/assets/engine/npm.tgz", "app/assets/engine/engine_manifest.json"]:
    p = os.path.join(dst, rel)
    if not os.path.isfile(p):
        inner[rel] = {"exists": False}
        continue
    hh = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            b = f.read(1024 * 1024)
            if not b:
                break
            hh.update(b)
    inner[rel] = {"exists": True, "size": os.path.getsize(p), "sha256": hh.hexdigest()}
log("INNER=" + json.dumps(inner, ensure_ascii=False))
with open(os.path.join(OUT, "inner-assets.json"), "w", encoding="utf-8") as f:
    json.dump(inner, f, ensure_ascii=False, indent=1)

log(f"DONE elapsed={time.time()-t0:.1f}s")
