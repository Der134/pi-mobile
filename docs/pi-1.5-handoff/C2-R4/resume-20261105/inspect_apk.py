import hashlib,json,zipfile
from pathlib import Path
out=Path(__file__).resolve().parent
apk=out/'app-c2-cli-probe-debug.apk'
h=hashlib.sha256()
with apk.open('rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
with zipfile.ZipFile(apk) as z:
 bad=z.testzip()
 native=[i for i in z.infolist() if i.filename.startswith('lib/')]
 cli=z.read('lib/arm64-v8a/libast_grep.so')
 manifest=z.read('assets/flutter_assets/assets/engine/engine_manifest.json')
 pi=z.read('assets/flutter_assets/assets/engine/pi.tgz')
 result={'apk_sha256':h.hexdigest(),'apk_bytes':apk.stat().st_size,'zip_bad':bad,'native_abis':sorted(set(x.filename.split('/')[1] for x in native)),'cli_sha256':hashlib.sha256(cli).hexdigest(),'cli_bytes':len(cli),'cli_uncompressed_sha256_matches_build':hashlib.sha256(cli).hexdigest()==hashlib.sha256((out/'artifacts/ast-grep-build-1').read_bytes()).hexdigest(),'pi_tgz_sha256':hashlib.sha256(pi).hexdigest(),'engine_manifest':json.loads(manifest)}
(out/'apk-inspection.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))
if bad or result['native_abis']!=['arm64-v8a']:raise SystemExit(1)
