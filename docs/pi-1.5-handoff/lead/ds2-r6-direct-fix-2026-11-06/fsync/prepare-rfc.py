import hashlib
import json
from pathlib import Path
import subprocess

out = Path(__file__).parent
task = Path((out.parent / 'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
base = task / 'rfc-src'
source = base / 'app/lib/engine_asset_transaction.dart'
source.parent.mkdir(parents=True, exist_ok=True)
original = (task / 'app/lib/engine_asset_transaction.dart').read_bytes()
source.write_bytes(original)
patch = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16/patches/product-rfc-staged-extract-flush.patch')
for flag in (['--check'], []):
    p = subprocess.run(['git','-c','core.autocrlf=false','apply',*flag,str(patch)],cwd=base,capture_output=True)
    assert p.returncode == 0, p.stderr.decode(errors='replace')
candidate = source.read_bytes()
(out/'candidate.dart').write_bytes(candidate)
probe = (out/'probe.dart').read_bytes()
assert probe.count(b"import 'package:pipocket/engine_asset_transaction.dart';") == 1
(out/'candidate-probe.dart').write_bytes(probe.replace(b"import 'package:pipocket/engine_asset_transaction.dart';",b"import 'candidate.dart';"))
sha = lambda data: hashlib.sha256(data).hexdigest()
(out/'RFC-INPUTS.json').write_text(json.dumps({'baseline_sha256':sha(original),'patch_sha256':sha(patch.read_bytes()),'candidate_sha256':sha(candidate),'patch_check_apply':True},indent=2),encoding='utf-8')
print('RFC patch check/apply and isolated candidate prepared')
