import hashlib
import json
from pathlib import Path

out = Path(__file__).parent
root = Path((out / 'ROOT.txt').read_text(encoding='utf-8'))
app = root / 'app'
files = list((app / 'lib').rglob('*.dart')) + list((app / 'android/app/src/main').rglob('*.kt'))
files += [app/'pubspec.yaml', app/'pubspec.lock', app/'android/app/build.gradle.kts', app/'android/gradle/wrapper/gradle-wrapper.properties']
records = {}
for p in sorted(files):
    records[p.relative_to(app).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
(out/'SOURCE-HASHES.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
print('source_files', len(records))
