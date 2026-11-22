
import hashlib, json, os, sys, zipfile, time

ZIP = r"F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\direct-closeout-2026-11-06\FINAL16\candidate-source.zip"
EXPECT_SHA = "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
EXPECT_BYTES = 427334154
DEST = r"C:/Users/12648/AppData/Local/Temp/pipocket-ds2-after-lead16-f1ca5672/src"
OUT = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/checks/ZIP-VALIDATION.json"

t0 = time.time()
res = {"zip": ZIP, "expected": {"sha256": EXPECT_SHA, "bytes": EXPECT_BYTES}}

# whole-file hash, double read
h1 = hashlib.sha256()
h2 = hashlib.sha256()
with open(ZIP, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h1.update(chunk)
with open(ZIP, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h2.update(chunk)
size = os.path.getsize(ZIP)
res["actual"] = {"sha256_1": h1.hexdigest(), "sha256_2": h2.hexdigest(), "bytes": size}
res["wholeFileMatch"] = (h1.hexdigest() == h2.hexdigest() == EXPECT_SHA and size == EXPECT_BYTES)

zf = zipfile.ZipFile(ZIP)
infos = zf.infolist()
res["memberCount"] = len(infos)
bad = []
dupes = []
seen = set()
total_uncompressed = 0
symlinks = 0
dirs = 0
for i in infos:
    name = i.filename
    total_uncompressed += i.file_size
    if name in seen:
        dupes.append(name)
    seen.add(name)
    # normalized path check
    norm = name.replace("\\", "/")
    if norm.startswith("/") or (len(norm) > 1 and norm[1] == ":") or ".." in norm.split("/"):
        bad.append(name)
    mode = (i.external_attr >> 16) & 0o170000
    if mode == 0o120000:
        symlinks += 1
    if i.is_dir():
        dirs += 1
res["duplicates"] = dupes
res["unsafeOrAbsoluteOrTraversal"] = bad
res["symlinkMembers"] = symlinks
res["dirMembers"] = dirs
res["uncompressedBytes"] = total_uncompressed
res["limits"] = {"maxMemberBytes": max(i.file_size for i in infos), "encrypted": sum(1 for i in infos if i.flag_bits & 1)}

# testzip = full CRC verification of every member
t1 = time.time()
testres = zf.testzip()
res["testzip"] = {"result": testres, "seconds": round(time.time() - t1, 3)}

# extract
os.makedirs(DEST, exist_ok=True)
t2 = time.time()
zf.extractall(DEST)
res["extract"] = {"dest": DEST, "seconds": round(time.time() - t2, 3)}

# post-extract member walk: double read hash of each file vs zip member CRC/size
mismatch = []
files = 0
for i in infos:
    if i.is_dir():
        continue
    p = os.path.join(DEST, i.filename.replace("/", os.sep))
    if not os.path.isfile(p):
        mismatch.append({"name": i.filename, "why": "missing"})
        continue
    files += 1
    st = os.path.getsize(p)
    if st != i.file_size:
        mismatch.append({"name": i.filename, "why": "size", "expected": i.file_size, "actual": st})
        continue
    crc = 0
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            crc = zipfile.crc32(chunk, crc)
    if crc != i.CRC:
        mismatch.append({"name": i.filename, "why": "crc", "expected": i.CRC, "actual": crc})
res["extractedFiles"] = files
res["memberRoundTripMismatches"] = mismatch
res["ok"] = (res["wholeFileMatch"] and not bad and not dupes and symlinks == 0 and testres is None and not mismatch)
res["seconds"] = round(time.time() - t0, 1)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=2)
print(json.dumps({k: res[k] for k in ["ok","memberCount","uncompressedBytes","symlinkMembers","testzip","extractedFiles","seconds"]}, indent=1))
print("mismatches:", len(mismatch))
