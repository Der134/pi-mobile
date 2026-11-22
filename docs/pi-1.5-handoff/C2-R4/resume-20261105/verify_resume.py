import argparse,hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent;manifest=p/'SHA256.json'
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as q:
  for b in iter(lambda:q.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def files():
 return sorted((x for x in p.rglob('*') if x.is_file() and x!=manifest),key=lambda x:x.relative_to(p).as_posix())
parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group(required=True)
group.add_argument('--write',action='store_true');group.add_argument('--verify',action='store_true')
args=parser.parse_args()
if args.write:
 data={'algorithm':'sha256','scope':'resume-20261105; excludes SHA256.json','files':{x.relative_to(p).as_posix():sha(x) for x in files()}}
 manifest.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
 print('WROTE',len(data['files']))
else:
 data=json.loads(manifest.read_text(encoding='utf8')); entries=data['files']
 actual={x.relative_to(p).as_posix():x for x in files()}
 missing=sorted(set(entries)-set(actual));extra=sorted(set(actual)-set(entries))
 mismatch=[k for k in sorted(set(entries)&set(actual)) if sha(actual[k])!=entries[k]]
 print(json.dumps({'expected':len(entries),'found':len(actual),'missing':missing,'extra':extra,'mismatch':mismatch},ensure_ascii=False))
 sys.exit(1 if missing or extra or mismatch else 0)
