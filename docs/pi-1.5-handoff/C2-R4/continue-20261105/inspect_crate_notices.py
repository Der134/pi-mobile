import hashlib,io,json,re,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
old=out.parent/'resume-20261105'
data=json.loads((out/'compiled-license-evidence.json').read_text(encoding='utf8'))
needed={(x['name'],x['version']) for x in data['no_archived_license_file'] if x['source'] is not None}
registry=old/'cargo-offline-registry.tar'
rows=[]
dest=out/'nested-notices';dest.mkdir(exist_ok=True)
with tarfile.open(registry,'r') as t:
    lookup={Path(x.name).name:x for x in t if x.isfile() and x.name.endswith('.crate')}
    for name,version in sorted(needed):
        filename=f'{name}-{version}.crate'
        member=lookup.get(filename)
        if member is None:
            rows.append({'crate':filename,'error':'not found in registry archive'});continue
        blob=t.extractfile(member).read()
        notices=[]
        with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as crate:
            for c in crate:
                leaf=Path(c.name).name
                if c.isfile() and re.search(r'^(licen[sc]e|copying|notice|copyright)(\.|$|[-_])',leaf,re.I):
                    b=crate.extractfile(c).read()
                    # Only write an untrusted archive member under our own directory, using a generated safe filename.
                    safe=re.sub(r'[^A-Za-z0-9._-]','_',c.name)
                    dst=dest/(name+'-'+version+'--'+safe)
                    dst.write_bytes(b)
                    notices.append({'archive_member':c.name,'saved':str(dst.relative_to(out)),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
        rows.append({'crate':filename,'crate_sha256':hashlib.sha256(blob).hexdigest(),'notice_candidates':notices})
result={'registry_sha256':hashlib.sha256(registry.read_bytes()).hexdigest(),'scope':'Only compiled registry crates lacking a top-level file in prior inventory; nested name matches are candidates, not a completed legal review','rows':rows}
(out/'nested-notice-evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'crates':len(rows),'with_candidates':[r['crate'] for r in rows if r.get('notice_candidates')],'without_candidates':[r['crate'] for r in rows if not r.get('notice_candidates')]},indent=2))
