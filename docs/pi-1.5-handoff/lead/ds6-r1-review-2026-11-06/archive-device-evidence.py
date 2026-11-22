import hashlib
import json
import shutil
from pathlib import Path

workspace = Path("D:/PiAndroidTemp/workspaces")
out = Path(__file__).resolve().parent / "device-evidence"
out.mkdir(exist_ok=False)
patterns = ["lead-tablet-collection-20261106-a", "lead-tablet-collection-20261106-b", "lead-semantics-2a69220e806649d0a21b10f21c5aaf2e", "lead-uia-diagnostic-5cd57b2b18cc4b19ba06e33e6e36821d", "lead-tablet-ui-b601c1d6b14b403ca86d076232962801", "lead-install-confirm-535ad2e6baed48e2ac2553d0326f2d5f", "lead-install-monitor-421300ea0d8840c18274227c33d64999", "lead-ui-action-*", "lead-tablet-visual"]
records = []
for pattern in patterns:
    for root in workspace.glob(pattern):
        for source in root.rglob("*"):
            if not source.is_file() or source.name in ("installed-base.apk", "installed.apk"):
                continue
            target = out / root.name / source.relative_to(root)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            a, b = hashlib.sha256(source.read_bytes()).hexdigest(), hashlib.sha256(target.read_bytes()).hexdigest()
            assert a == b
            records.append({"source": str(source), "path": target.relative_to(out).as_posix(), "sha256": b, "bytes": target.stat().st_size})
(out / "SHA256.json").write_text(json.dumps({"files": records, "excluded": "installed APK copies equal the archived build APK; exact hashes in install/collection JSON"}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"output": str(out), "files": len(records)}))
