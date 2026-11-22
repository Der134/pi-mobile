"""Verify and replay the archived LSP packages without npm or downloads."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

if len(sys.argv) != 2:
    raise SystemExit('Usage: python replay-lsp.py <new-system-temp-directory>')
out = Path(sys.argv[1]).resolve()
temp_root = Path(tempfile.gettempdir()).resolve()
if out == temp_root or not out.is_relative_to(temp_root):
    raise SystemExit('Output must be a new directory inside the system temporary directory')
out.mkdir(parents=True, exist_ok=False)
here = Path(__file__).resolve().parent
assets = here / 'offline-lsp'
packages = json.loads((assets / 'PACKAGES.json').read_text(encoding='utf-8'))
for item in packages:
    archive = assets / item['file']
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != item['sha256']:
        raise SystemExit('Archive SHA256 mismatch: ' + item['file'])
    sri = 'sha512-' + base64.b64encode(hashlib.sha512(data).digest()).decode()
    if sri != item['integrity']:
        raise SystemExit('Registry integrity mismatch: ' + item['file'])
    staging = out / ('extract-' + item['name'])
    with tarfile.open(archive, 'r:gz') as tar:
        tar.extractall(staging, filter='data')
    target = out / 'node_modules' / item['name']
    target.parent.mkdir(exist_ok=True)
    (staging / 'package').rename(target)
    staging.rmdir()

repo = here.parents[3]
args = [r'D:\Programs\nodejs\node.exe', str(repo / 'docs/pi-1.5-handoff/C2-R3/lsp_probe.cjs'),
        str(out / 'node_modules/typescript-language-server'),
        str(out / 'node_modules/typescript'), str(out / 'probe')]
proc = subprocess.run(args, cwd=out, capture_output=True, timeout=45)
(out / 'probe.stdout').write_bytes(proc.stdout)
(out / 'probe.stderr').write_bytes(proc.stderr)
(out / 'command.json').write_text(json.dumps({'argv': args, 'cwd': str(out), 'exit': proc.returncode}, indent=2), encoding='utf-8')
print(str(out / 'probe/result.json'))
raise SystemExit(proc.returncode)
