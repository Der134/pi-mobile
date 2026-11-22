import hashlib, json, pathlib, subprocess, sys
if len(sys.argv)!=2:raise SystemExit('usage: python apply_trace_safe.py ISOLATED_SOURCE_ROOT')
root=pathlib.Path(sys.argv[1]).resolve();here=pathlib.Path(__file__).resolve().parent
file=root/'app/lib/engine_service.dart';patch=here/'trace-safe.patch';frozen=json.loads((here/'frozen.json').read_text(encoding='utf8'))
def sha(b):return hashlib.sha256(b).hexdigest()
if sha(file.read_bytes())!='2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317':raise RuntimeError('unexpected base engine')
if sha(patch.read_bytes())!=frozen['trace_patch_sha256']:raise RuntimeError('patch mismatch')
for a in [['git','apply','--check',str(patch)],['git','apply',str(patch)]]:subprocess.run(a,cwd=root,check=True)
raw=file.read_bytes().replace(b'\r\n',b'\n')
if sha(raw)!=frozen['engine_sha256']:raise RuntimeError('target bytes mismatch')
file.write_bytes(raw)
if sha(file.read_bytes())!=frozen['engine_sha256']:raise RuntimeError('write mismatch')
print('diagnostic source matched',frozen['engine_sha256'])
