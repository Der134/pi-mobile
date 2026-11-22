import hashlib
import json
from pathlib import Path
import tarfile
import time

out = Path(__file__).parent
root = Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
engine = root/'app/assets/engine'
support = root/'ds1-fsync-probe/support'
target = support/'npm/lib/cli.js'
with tarfile.open(engine/'npm.tgz', 'r:gz') as tar:
    original = tar.extractfile('npm/lib/cli.js').read()
assert len(original) == 419 and target.read_bytes() == b''
target.write_bytes(original)

def check():
    start = time.perf_counter()
    total = 0
    count = 0
    failures = []
    for archive, destination in [('pi.tgz','pi-apk'),('npm.tgz','npm')]:
        with tarfile.open(engine/archive, 'r:gz') as tar:
            for item in tar:
                if not item.isfile():
                    continue
                parts = Path(item.name).parts
                assert len(parts) >= 2 and parts[0] == destination and '..' not in parts
                actual = support.joinpath(*parts)
                source = tar.extractfile(item).read()
                count += 1
                total += len(source)
                try: data = actual.read_bytes()
                except OSError: failures.append(item.name); continue
                if hashlib.sha256(data).digest() != hashlib.sha256(source).digest(): failures.append(item.name)
    return {'elapsed_ms': round((time.perf_counter()-start)*1000), 'archive_file_count':count, 'archive_file_bytes':total, 'mismatches':failures}

baseline = check()
assert baseline['mismatches'] == []
target.write_bytes(b'')
damaged = check()
assert damaged['mismatches'] == ['npm/lib/cli.js']
target.write_bytes(original)
report = {'baseline':baseline, 'controlled_truncation':damaged, 'note':'Python full file SHA-256 comparison against actual tgz contents, host timing only; it excludes unexpected extra files and is not the Dart production implementation.'}
(out/'FULLCHECK.json').write_text(json.dumps(report, indent=2),encoding='utf-8')
print(json.dumps(report,indent=2))
