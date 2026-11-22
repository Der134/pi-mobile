import hashlib, json, os, sys, tarfile

SRC = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz"
DEST = os.path.join(sys.argv[1], "engine")
EXPECT = "65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c"
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
assert sha(SRC) == EXPECT, "pi.tgz hash mismatch"
os.makedirs(DEST, exist_ok=True)
with tarfile.open(SRC, "r:gz") as tar:
    names = tar.getnames()
    bad = [n for n in names if n.startswith("/") or ".." in n.split("/")]
    assert not bad, bad[:5]
    tar.extractall(DEST)
findings = {}
for rel in ["pi-apk/dist/cli.js", "pi-apk/package.json"]:
    p = os.path.join(DEST, rel)
    findings[rel] = {"exists": os.path.exists(p), "bytes": os.path.getsize(p) if os.path.exists(p) else None}
out = {"piTgzSha256": EXPECT, "extractedTo": DEST, "members": len(names), "findings": findings}
os.makedirs(os.path.join(sys.argv[2], "checks"), exist_ok=True)
json.dump(out, open(os.path.join(sys.argv[2], "checks", "ENGINE-ASSET.json"), "w", encoding="utf-8"), indent=1)
print(json.dumps(out))
