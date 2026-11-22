import base64
import hashlib
import json
from pathlib import Path

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
npm = task / 'fixed-npm/npm/node_modules'
files = [npm / 'web-tree-sitter/package.json', npm / 'web-tree-sitter/tree-sitter.cjs', npm / 'web-tree-sitter/tree-sitter.wasm', npm / 'pi-lens/grammars/tree-sitter-typescript.wasm', task / 'candidate/app/assets/engine/pi.tgz', task / 'candidate/app/assets/engine/engine_manifest.json', task / 'candidate/app/pubspec.lock']
rows = []
for p in files:
    data = p.read_bytes()
    rows.append({'path':str(p.relative_to(task)), 'bytes':len(data), 'sha256':hashlib.sha256(data).hexdigest()})
offline = out.parent / 'lead/C2-R3-review/offline-lsp'
packages = json.loads((offline / 'PACKAGES.json').read_text(encoding='utf-8'))
for package in packages:
    p = offline / package['file']
    data = p.read_bytes()
    if hashlib.sha256(data).hexdigest() != package['sha256'] or 'sha512-' + base64.b64encode(hashlib.sha512(data).digest()).decode() != package['integrity']:
        raise RuntimeError('package integrity mismatch: ' + str(p))
result = {'assets':rows, 'web_tree_sitter_version':json.loads((npm / 'web-tree-sitter/package.json').read_text(encoding='utf-8'))['version'], 'engine_manifest':json.loads((task / 'candidate/app/assets/engine/engine_manifest.json').read_text(encoding='utf-8')), 'verified_lsp_packages':packages, 'scope':'fixed source assets; does not prove device load or production deployment'}
(out / 'fixed-assets.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(json.dumps(result, indent=2, ensure_ascii=False))
