import hashlib, json, pathlib
out=pathlib.Path(__file__).resolve().parent
m=json.loads((out/'SHA256.json').read_text(encoding='utf8'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
bad=[]
for kind,items in [('input',m['inputs']),('output',m['outputs'])]:
    for e in items:
        p=pathlib.Path(e['path']) if kind=='input' else out/e['path']
        actual=sha(p) if p.is_file() else None
        if actual != e['sha256']: bad.append({'kind':kind,'path':str(p),'expected':e['sha256'],'actual':actual})
print(json.dumps({'inputs':len(m['inputs']),'outputs':len(m['outputs']),'mismatches':bad},ensure_ascii=False,indent=2))
raise SystemExit(1 if bad else 0)
