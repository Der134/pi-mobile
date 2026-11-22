import hashlib, json, pathlib
out=pathlib.Path(__file__).resolve().parent
root=out.parents[2]
def info(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return {'bytes':p.stat().st_size,'sha256':h.hexdigest()}
inputs=json.loads((out/'input-hashes.json').read_text(encoding='utf8'))['inputs']
for rel in ['docs/pi-1.5-handoff/C3/fixed-npm.tgz','docs/pi-1.5-handoff/C3/config/agent/extensions/probe-faux.ts','docs/pi-1.5-handoff/lead/W4-followup/device-fixtures/probe-faux.ts','pipocket/app/pubspec.lock']:
    p=root/rel
    inputs.append({'path':str(p),**info(p)})
outputs=[]
for p in sorted(out.rglob('*')):
    if p.is_file() and p.name!='SHA256.json':
        if p.name.lower()=='auth.json': raise RuntimeError('unexpected auth file')
        outputs.append({'path':p.relative_to(out).as_posix(),**info(p)})
(out/'SHA256.json').write_text(json.dumps({'inputs':inputs,'outputs':outputs,'self_excluded':True},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('inputs',len(inputs),'outputs',len(outputs))
