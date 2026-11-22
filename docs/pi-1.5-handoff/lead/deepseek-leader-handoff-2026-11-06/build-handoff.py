import hashlib
import json
import shutil
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
base = root.parents[1]
dispatch = Path("D:/PiAndroidDispatch/pi-1.5-deepseek-leader-handoff-20261106")
assert not dispatch.exists()
dispatch.mkdir(parents=True)
references = {
    "final16-source": base / "lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip",
    "ds1-standard-entry": Path("D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/files/entry/Run-IsolatedHostCase.ps1"),
    "ds3-receipt": base / "lead/ds3-r3b-acceptance-2026-11-06/README.md",
    "ds4-bundle": base / "deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525/bundles/schema-documents-bundle-runtime.zip",
    "ds2-r4-report": base / "deepseek-workers/DS2-after-lead16-R4/REPORT.md",
    "ds2-r4-open-items": base / "deepseek-workers/DS2-after-lead16-R4/OPEN-ITEMS.json",
    "ds2-r4-manifest": base / "deepseek-workers/DS2-after-lead16-R4/SHA256.json",
    "ds5-review": base / "lead/ds5-phase-a-review-2026-11-06/README.md",
    "ds6-device-results": base / "lead/ds6-r1-review-2026-11-06/DEVICE-RESULT.md",
    "docs-research": base / "W2/W2-DOCS.md",
    "probe-apk": base / "lead/ds6-r1-review-2026-11-06/ui-probe-build/pipocket-ui-probe-debug.apk",
}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

index = {key: {"path": str(p), "bytes": p.stat().st_size, "sha256": digest(p)} for key, p in references.items()}
expected = {"final16-source": "7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659", "ds1-standard-entry": "7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80", "ds4-bundle": "ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87", "probe-apk": "7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9"}
assert all(index[k]["sha256"] == v for k, v in expected.items())
(root / "INPUTS.json").write_text(json.dumps({"classification": "FACT", "scope": "read-only snapshots; DS2 not accepted", "references": index}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for filename in ("HANDOFF.md", "START-HERE.md", "INPUTS.json"):
    shutil.copyfile(root / filename, dispatch / filename)
(dispatch / "Run-Leader.cmd").write_bytes(b'@echo off\r\ncall "F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\lead\\disk-cleanup-2026-11-06\\Use-ProjectTemp.cmd" %*\r\nexit /b %errorlevel%\r\n')
shutil.copyfile(Path("D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/Verify-Environment.py"), dispatch / "Verify-Environment.py")
entries = {p.name: {"sha256": digest(p), "bytes": p.stat().st_size} for p in sorted(dispatch.iterdir()) if p.is_file()}
manifest = {"algorithm": "SHA256", "selfIncluded": False, "scope": "handoff documents only; external artifacts referenced in INPUTS.json", "files": entries}
(dispatch / "SHA256.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for _ in range(2):
    assert all(digest(dispatch / name) == info["sha256"] and (dispatch / name).stat().st_size == info["bytes"] for name, info in entries.items())
zip_path = Path(str(dispatch) + ".zip")
assert not zip_path.exists()
with zipfile.ZipFile(zip_path, "x", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(dispatch.iterdir()):
        z.write(p, p.name)
with zipfile.ZipFile(zip_path) as z:
    assert z.testzip() is None and len(z.namelist()) == len(entries) + 1
    assert all(z.read(p.name) == p.read_bytes() for p in dispatch.iterdir())
out = {"directory": str(dispatch), "listed": len(entries), "zip": str(zip_path), "zipSha256": digest(zip_path), "manifestSha256": digest(dispatch / "SHA256.json"), "fDDocumentBytesMatch": all((root / n).read_bytes() == (dispatch / n).read_bytes() for n in ("HANDOFF.md", "START-HERE.md", "INPUTS.json")), "zipClean": True, "doubleRead": True}
(root / "DELIVERY-VERIFY.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
