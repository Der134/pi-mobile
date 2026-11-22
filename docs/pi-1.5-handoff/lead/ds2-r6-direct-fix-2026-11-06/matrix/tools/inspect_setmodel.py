#!/usr/bin/env python3
"""Read frozen APK/tar bytes only; extract bounded setModel source snippets to a report."""
import hashlib
import io
import json
from pathlib import Path
import re
import tarfile
import zipfile

root = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
apk = root / 'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk'
expected = '25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc'
h = hashlib.sha256()
with apk.open('rb') as f:
    for chunk in iter(lambda: f.read(1024 * 1024), b''): h.update(chunk)
if h.hexdigest() != expected: raise ValueError('APK hash mismatch')
with zipfile.ZipFile(apk) as z:
    paths = [n for n in z.namelist() if n.endswith('/assets/engine/pi.tgz')]
    if len(paths) != 1: raise ValueError('APK pi asset is ambiguous')
    tgz = z.read(paths[0])
with tarfile.open(fileobj=io.BytesIO(tgz), mode='r:gz') as t:
    names = [m for m in t.getmembers() if m.isfile() and m.name.endswith(('.js', '.mjs'))]
    matches = []
    for member in names:
        if member.size > 40 * 1024 * 1024: continue
        data = t.extractfile(member).read()
        if b'setModel' not in data: continue
        lines = data.decode('utf-8', 'replace').splitlines()
        found = []
        for i, line in enumerate(lines):
            if re.search(r'\bsetModel\s*[:=(]', line):
                found.append({'line': i + 1, 'text': '\n'.join(lines[max(0,i-3):min(len(lines),i+12)])[:5000]})
        if found: matches.append({'member': member.name, 'sha256': hashlib.sha256(data).hexdigest(), 'matches': found})
result = {'apk_sha256': expected, 'pi_asset_path': paths[0], 'pi_tgz_sha256': hashlib.sha256(tgz).hexdigest(), 'files': matches}
dest = root / 'matrix/checks/SETMODEL-SOURCE.json'
with dest.open('x', encoding='utf-8') as f: json.dump(result, f, indent=2); f.write('\n')
print(json.dumps({'output': str(dest), 'pi_tgz_sha256': result['pi_tgz_sha256'], 'files': [{'member': x['member'], 'count': len(x['matches'])} for x in matches]}, indent=2))
