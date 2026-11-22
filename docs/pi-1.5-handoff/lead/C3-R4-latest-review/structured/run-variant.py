from pathlib import Path
import json,subprocess,sys

out=Path(__file__).resolve().parent
info=json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))
variant=Path(info['baseline'] if len(sys.argv)>2 and sys.argv[2]=='baseline' else info['variant'])
if len(sys.argv)>2 and sys.argv[2]=='proposal':variant=variant.parent/'variant-linear-proposal'
name=sys.argv[1]
service=(variant/'app/lib/engine_service.dart').read_text(encoding='utf8')
start=service.index('  String _c3RedactFrame(')
end=service.index('\n\n  // C3-R3 diagnostic',start)
helper=service[start:end]
script=(out/'variant_probe.dart').read_text(encoding='utf8').replace('__HELPER__',helper)
(variant/'probe.dart').write_text(script,encoding='utf8')
args=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run',str(variant/'probe.dart'),str(out/(name+'-result.json'))]
r=subprocess.run(args,cwd=variant,capture_output=True,timeout=60)
(out/(name+'.stdout')).write_bytes(r.stdout);(out/(name+'.stderr')).write_bytes(r.stderr)
(out/(name+'-command.json')).write_text(json.dumps({'args':args,'exit':r.returncode,'method':'helper extracted from actual variant EngineService; real variant and baseline EngineLog imports'},indent=2),encoding='utf8')
result=json.loads((out/(name+'-result.json')).read_text(encoding='utf8'))
print(json.dumps({'name':name,'exit':r.returncode,'cases':result['cases'],'failures':result['failures'],'failed':[c['name'] for c in result['results'] if not c['ok']]}))
