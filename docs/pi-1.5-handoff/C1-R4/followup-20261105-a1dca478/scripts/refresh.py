import pathlib,json,hashlib
r=pathlib.Path(__file__).resolve().parents[1];rows=[]
for p in sorted(r.rglob('*')):
 if p.is_file() and p!=r/'SHA256.json':rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(r/'SHA256.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8');print(len(rows))
