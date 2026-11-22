import hashlib
import json
from pathlib import Path

root = Path(__file__).parent
temp = Path(json.loads((root / 'TEMP.json').read_text(encoding='utf-8'))['root'])
expected = {
    'tests-rfc-closeout-first-save-budget-fixed.patch': 'f131a670f9e1addbdbcb1a656b297ebc5cd65bb1ffc24f9dc3399e357cc2dbd0',
    'tests-rfc-first-save-budget-narrow.patch': 'afbd3b29970ad3ce6ffedaf5bf1e76de5cb02bc01dfbb21999229ab3b911c314',
}
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
for name, value in expected.items():
    if digest(root / name) != value:
        raise ValueError('Patch hash mismatch: ' + name)
(root / 'final-seal.json').write_text(json.dumps({'ownedTempExistsAfterRejectedAction': temp.exists(),
    'originalHandoffsModified': False, 'deviceActions': 0, 'correctedPatchHashes': expected}, indent=2) + '\n', encoding='utf-8')
files = sorted(p for p in root.rglob('*') if p.is_file() and p.name != 'SHA256.json')
entries = {p.relative_to(root).as_posix(): digest(p) for p in files}
again = {p.relative_to(root).as_posix(): digest(p) for p in files}
if entries != again:
    raise ValueError('Seal read mismatch')
(root / 'SHA256.json').write_text(json.dumps({'algorithm': 'SHA256', 'excludes': ['SHA256.json'],
    'fileCount': len(entries), 'files': entries}, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'fileCount': len(entries), 'mismatches': 0, 'tempExists': temp.exists()}))
