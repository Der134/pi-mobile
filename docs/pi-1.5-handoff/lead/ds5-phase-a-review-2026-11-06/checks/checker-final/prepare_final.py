"""Add input-stability check to the received narrow checker after-image."""
from pathlib import Path
import difflib
import hashlib
import json

LEAD = Path(__file__).resolve().parents[2]
OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/scripts/verify_final_apk.py')
BASE = LEAD/'independent/checker-fix/verify_final_apk.py'
TARGET = LEAD/'files/scripts/verify_final_apk.py'
raw = BASE.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='70a1c49e84ee2011bf1c352e572001ade0f376adf1dc30d958cb3fdc26574622'
text = raw.decode('utf-8')
before = '    result["problems"] = problems\n'
assert text.count(before)==1
guard = '''    initial_inputs = [("apk", apk, result["apkFile"])]
    initial_inputs += [("asset:" + name, src_assets / name,
                        {"sha256": rec["sourceSha256"], "bytes": rec["sourceBytes"]})
                       for name, rec in asset_records.items()]
    initial_inputs += [("native:" + name, app / "android/app/src/main/jniLibs/arm64-v8a" / name,
                        {"sha256": rec["sourceSha256"], "bytes": rec["sourceBytes"]})
                       for name, rec in native_records.items()]
    rechecks = {}
    for label, path, initial in initial_inputs:
        record = {"path": str(path), "initial": dict(initial)}
        try:
            final = {"sha256": sha_file(path), "bytes": path.stat().st_size}
        except OSError as exc:
            record.update({"unchanged": False, "error": type(exc).__name__ + ": " + str(exc)})
            problems.append("input unavailable during final recheck: " + label)
        else:
            record.update({"final": final, "unchanged": final == initial})
            if final != initial:
                problems.append("input changed during checks: " + label)
        rechecks[label] = record
    result["finalInputRecheck"] = rechecks
'''
text = text.replace(before,guard+before)
TARGET.write_bytes(text.encode('utf-8'))
patch = ''.join(difflib.unified_diff(OLD.read_text(encoding='utf-8').splitlines(keepends=True),text.splitlines(keepends=True),
                                   fromfile='a/scripts/verify_final_apk.py',tofile='b/scripts/verify_final_apk.py'))
(LEAD/'patches/verify-final-apk.patch').write_bytes(patch.encode('utf-8'))
print(json.dumps({'candidateSha256':hashlib.sha256(TARGET.read_bytes()).hexdigest(),'candidateBytes':TARGET.stat().st_size,
                  'cumulativePatchSha256':hashlib.sha256(patch.encode()).hexdigest()},indent=2))
