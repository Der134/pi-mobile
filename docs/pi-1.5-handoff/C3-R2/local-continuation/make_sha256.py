import pathlib,json,hashlib,datetime
out=pathlib.Path(__file__).resolve().parent
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
files=[]
for p in sorted(out.rglob('*')):
 if not p.is_file() or p.name=='SHA256.json':continue
 files.append({'path':p.relative_to(out).as_posix(),'sha256':sha(p),'bytes':p.stat().st_size})
references={}
for name in ('input-hashes.json','c3-input-check.json','w4-input-check.json','c3r2-input-check.json','c3r2-output-check.json','candidate-before.json'):
 p=out/name
 references[name]=json.loads(p.read_text(encoding='utf8'))
result={'generated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outputs':files,'input_and_source_details':references,'manifest_self_hash':'omitted to avoid self-reference'}
(out/'SHA256.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('outputs',len(files),flush=True)
