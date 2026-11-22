import hashlib
import json
import shutil
from pathlib import Path

out = Path(__file__).resolve().parent
packet = out.parents[1] / 'C1-R3'
before = out / 'before'
before.mkdir(exist_ok=True)
names = ['COVERAGE-ROWS.json', 'COVERAGE.md', 'scripts/coverage-r3.py', 'SHA256.json']
for name in names:
    target = before / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert target.read_bytes() == (packet / name).read_bytes(), 'Do not overwrite original audit evidence'
    else:
        shutil.copyfile(packet / name, target)

path = packet / 'COVERAGE-ROWS.json'
text = path.read_bytes().decode('utf-8')
rows = json.loads(text)
changed = []
replacements = {}
old = '本轮未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。'
new = '历史R2：未取得足以关闭本行的实际路径断言；不因兄弟项通过推定。'
for row in rows:
    if row['status'] == 'FACT_LOCAL' and row['conditionsHit'].startswith(old):
        a = json.dumps(row['conditionsHit'], ensure_ascii=False)
        b = json.dumps(row['conditionsHit'].replace(old, new, 1), ensure_ascii=False)
        replacements[a] = b
        changed.append(row['id'])
assert len(changed) == 17
for a, b in replacements.items():
    assert text.count(a) >= 1
    text = text.replace(a, b)
# The actual invalid fixture uses tags: [], as shown in the frozen script and replay.
needle = '"invalid": {\r\n        "limit": "bad",\r\n        "tags": "one"'
assert text.count(needle) == 4
text = text.replace(needle, needle.replace('"tags": "one"', '"tags": []'))
path.write_bytes(text.encode('utf-8'))

path = packet / 'COVERAGE.md'
text = path.read_bytes().decode('utf-8')
needle = "'invalid': {'limit': 'bad', 'tags': 'one'}"
assert text.count(needle) == 4
path.write_bytes(text.replace(needle, "'invalid': {'limit': 'bad', 'tags': []}").encode('utf-8'))

path = packet / 'scripts/coverage-r3.py'
text = path.read_bytes().decode('utf-8')
needle = "  x['conditionsHit']+=' R3: '"
assert text.count(needle) == 1
text = text.replace(needle, "  x['conditionsHit']=x['conditionsHit'].replace('本轮未取得足以关闭本行', '历史R2：未取得足以关闭本行', 1)\r\n" + needle)
needle = "'invalid':{'limit':'bad','tags':'one'}"
assert text.count(needle) == 1
text = text.replace(needle, "'invalid':{'limit':'bad','tags':[]}")
compile(text, str(path), 'exec')
path.write_bytes(text.encode('utf-8'))

records = json.loads((packet / 'SHA256.json').read_text(encoding='utf-8-sig'))
for row in records:
    data = (packet / row['path']).read_bytes()
    row['sha256'] = hashlib.sha256(data).hexdigest()
    row['bytes'] = len(data)
(packet / 'SHA256.json').write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding='utf-8')
(out / 'wording-fixes.json').write_text(json.dumps({
    'historicalPrefixRows': changed,
    'invalidTagsCorrectedRows': ['coding-agent-005', 'ai-001', 'ai-002', 'ai-003'],
    'countsUnchanged': True,
    'basis': 'C1-R3/scripts/sessions-r3-v2.mjs and leader replay/sessions-r3-v2/validation-invalid.json',
    'files': [{'path': name, 'before': hashlib.sha256((before / name).read_bytes()).hexdigest(),
               'after': hashlib.sha256((packet / name).read_bytes()).hexdigest()} for name in names]
}, ensure_ascii=False, indent=2), encoding='utf-8')
print('17 historical labels and 4 invalid-input descriptions corrected; generator syntax valid')
