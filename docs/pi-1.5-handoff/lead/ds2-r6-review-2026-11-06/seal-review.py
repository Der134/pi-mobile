import hashlib
import json
import shutil
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
target = Path("D:/PiAndroidDispatch/pi-1.5-ds2-r6-review-20261106")
assert not target.exists()

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

verification = json.loads((root / "VERIFICATION.json").read_text(encoding="utf-8"))
source = root.parents[1] / "deepseek-workers/DS2-after-lead16-R6"
assert sha(source / "SHA256.json") == verification["R6"]["manifestSha256"]
paths = [p for p in root.rglob("*") if p.is_file() and p.name not in ("SHA256.json", "DELIVERY-VERIFY.json")]
target.mkdir(parents=True)
records = {}
for p in paths:
    rel = p.relative_to(root).as_posix()
    dest = target / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(p, dest)
    records[rel] = {"sha256": sha(p), "bytes": p.stat().st_size}
    assert sha(dest) == records[rel]["sha256"]
manifest = {"algorithm": "SHA256", "selfIncluded": False, "excluded": ["SHA256.json", "DELIVERY-VERIFY.json"], "scope": "review and corrections only; R6 original remains an external read-only dependency", "files": records}
data = (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
for directory in (root, target):
    (directory / "SHA256.json").write_bytes(data)
for _ in range(2):
    assert all(sha(target / name) == info["sha256"] and sha(root / name) == info["sha256"] for name, info in records.items())
zip_path = Path(str(target) + ".zip")
with zipfile.ZipFile(zip_path, "x", zipfile.ZIP_DEFLATED) as archive:
    for p in sorted(target.rglob("*")):
        if p.is_file():
            archive.write(p, p.relative_to(target).as_posix())
with zipfile.ZipFile(zip_path) as archive:
    assert archive.testzip() is None
    assert all(archive.read(name) == (target / name).read_bytes() for name in archive.namelist())
result = {"directory": str(target), "listed": len(records), "actualBeforeSealRecord": len(records) + 1, "manifestSha256": sha(target / "SHA256.json"), "zip": str(zip_path), "zipSha256": sha(zip_path), "zipClean": True, "twoReads": True, "sourceManifestUnchanged": sha(source / "SHA256.json") == verification["R6"]["manifestSha256"], "deviceCommands": 0, "productSourceChanges": 0, "cleanupPerformed": False}
record = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
(root / "DELIVERY-VERIFY.json").write_bytes(record)
Path(str(target) + "-DELIVERY.json").write_bytes(record)
print(json.dumps(result, ensure_ascii=False))
