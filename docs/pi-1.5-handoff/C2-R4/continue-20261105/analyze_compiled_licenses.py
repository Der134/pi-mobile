import hashlib, json, re
from pathlib import Path
out=Path(__file__).resolve().parent
previous=out.parent/'resume-20261105'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
inventory_path=previous/'crate-license-inventory.json'
inventory=json.loads(inventory_path.read_text(encoding='utf8'))
by_key={(p['name'],p['version']):p for p in inventory}
builds=[]
for n in (1,2):
    p=previous/f'build-evidence-{n}'/'build.stderr'
    content=p.read_text(encoding='utf8',errors='replace')
    found=sorted(set(re.findall(r'^\s*Compiling\s+([^\s]+)\s+v([^\s]+)',content,re.MULTILINE)))
    builds.append({'file':str(p),'sha256':sha(p),'compiled':[{'name':a,'version':b} for a,b in found]})
sets=[{(r['name'],r['version']) for r in b['compiled']} for b in builds]
rows=[]
for name,version in sorted(sets[0]):
    p=by_key.get((name,version))
    rows.append({'name':name,'version':version,'inventory_matched':p is not None,'source':p.get('source') if p else None,'license':p.get('license') if p else None,'archived_files':[x['archived'] for x in p.get('files',[])] if p else []})
result={'scope':'Cargo Compiling lines: includes build-time/host crates; not a proof of runtime or license closure','inventory_sha256':sha(inventory_path),'builds':builds,'same_compilation_set':sets[0]==sets[1],'count':len(rows),'no_archived_license_file':[x for x in rows if not x['archived_files']],'no_license_declaration':[x for x in rows if not x['license']],'unmatched':[x for x in rows if not x['inventory_matched']],'rows':rows}
(out/'compiled-license-evidence.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
print(json.dumps({k:result[k] for k in ['same_compilation_set','count','no_archived_license_file','no_license_declaration','unmatched']},indent=2))
