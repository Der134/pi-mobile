#!/usr/bin/env python3
"""Verify the common source archive by hash, ZIP integrity and member safety, then extract."""
import hashlib, json, os, sys, time, zipfile

ZIP = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip"
EXPECT_SHA = "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659"
EXPECT_SIZE = 427334154
EXPECT_FILES = 622
TEMP_ROOT = sys.argv[1]
DEST = os.path.join(TEMP_ROOT, "repo")
RESULT = sys.argv[2]

res = {"zip": ZIP, "tempRoot": TEMP_ROOT, "dest": DEST, "steps": {}}
t0 = time.time()

def step(name, **kv):
    res["steps"][name] = {"at": round(time.time() - t0, 3), **kv}

st = os.stat(ZIP)
res["size"] = st.st_size
res["sizeMatch"] = st.st_size == EXPECT_SIZE
step("stat", ok=res["sizeMatch"], size=st.st_size)

h = hashlib.sha256()
with open(ZIP, "rb") as f:
    while True:
        b = f.read(1024 * 1024)
        if not b:
            break
        h.update(b)
res["sha256"] = h.hexdigest()
res["sha256Match"] = res["sha256"] == EXPECT_SHA
step("sha256", ok=res["sha256Match"], sha256=res["sha256"], seconds=round(time.time()-t0,3))

with zipfile.ZipFile(ZIP) as z:
    bad = z.testzip()
    infos = z.infolist()
    res["memberCount"] = len(infos)
    files = [i for i in infos if not i.is_dir()]
    dirs = [i for i in infos if i.is_dir()]
    res["fileMembers"] = len(files)
    res["dirMembers"] = len(dirs)
    res["testzip"] = bad
    unsafe = []
    for i in infos:
        n = i.filename
        if n.startswith("/") or n.startswith("\\") or ":\\" in n or n.startswith("\\\\"):
            unsafe.append({"name": n, "why": "absolute"})
            continue
        parts = n.replace("\\", "/").split("/")
        if any(p == ".." for p in parts):
            unsafe.append({"name": n, "why": "traversal"})
            continue
        # symlink detection: unix mode in external_attr
        mode = (i.external_attr >> 16) & 0xFFFF
        if mode and (mode & 0o170000) == 0o120000:
            unsafe.append({"name": n, "why": "symlink"})
    res["unsafeMembers"] = unsafe
    res["duplicateNames"] = len(infos) - len({i.filename for i in infos})
    step("zipscan", testzip=bad, members=len(infos), fileMembers=len(files), unsafe=len(unsafe))
    if bad is not None:
        res["verdict"] = "FAIL_TESTZIP"
    elif unsafe:
        res["verdict"] = "FAIL_UNSAFE_MEMBERS"
    elif not res["sha256Match"] or not res["sizeMatch"]:
        res["verdict"] = "FAIL_HASH"
    elif len(files) != EXPECT_FILES:
        res["verdict"] = "FAIL_FILE_COUNT"
    else:
        res["verdict"] = "OK"
    if res["verdict"] == "OK":
        os.makedirs(DEST, exist_ok=True)
        z.extractall(DEST)
        res["extractedAt"] = round(time.time() - t0, 3)
        # verify extracted file count / bytes
        nf = 0
        nb = 0
        for root, _d, fs in os.walk(DEST):
            for f in fs:
                nf += 1
                nb += os.path.getsize(os.path.join(root, f))
        res["extractedFiles"] = nf
        res["extractedBytes"] = nb
        res["extractedMatchesMembers"] = nf == len(files)
        step("extract", files=nf, bytes=nb, seconds=round(time.time()-t0,3))
    else:
        step("extract", skipped=True)

res["totalSeconds"] = round(time.time() - t0, 3)
with open(RESULT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps({k: res[k] for k in ("verdict","sha256","sha256Match","size","sizeMatch","testzip","memberCount","fileMembers","dirMembers","unsafeMembers","duplicateNames","extractedFiles","extractedBytes","totalSeconds")}, ensure_ascii=False))
