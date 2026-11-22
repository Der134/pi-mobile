import hashlib, json, os, shutil
from pathlib import Path
DELIV = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS3-R1")
PHONE = Path(r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-fixes/phone")
FIX = DELIV / "fixtures"
FIX.mkdir(exist_ok=True)
names = ["sequence-error-final.json", "sequence-success-final.json",
         "sequence-engine-before-stop.json", "sequence-engine-tab.json",
         "abort-cards-a-b.json"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()
rows = []
for name in names:
    src = PHONE / name
    dst = FIX / ("archived-" + name)
    shutil.copyfile(src, dst)
    rows.append({"source": str(src.relative_to(Path(r"F:/workspace/pi-mobile"))).replace("\\", "/"),
                 "copy": "fixtures/archived-" + name,
                 "bytes": dst.stat().st_size, "sha256": sha(dst),
                 "sourceSha256": sha(src), "match": sha(src) == sha(dst)})
record = {"classification": "FACT: byte copies of archived real AndroidCLI dumps; read-only originals",
          "files": rows, "allMatch": all(r["match"] for r in rows)}
(DELIV / "fixtures" / "FIXTURES.json").write_text(json.dumps(record, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps({"fixtures": len(rows), "allMatch": record["allMatch"]}))
