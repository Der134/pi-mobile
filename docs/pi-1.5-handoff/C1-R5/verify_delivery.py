import hashlib, json, zipfile
from pathlib import Path
from collections import Counter

OUT=Path(__file__).resolve().parent
def load(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
manifest=load(OUT/'SHA256.json')
for r in manifest:
    p=(OUT/r['path']).resolve()
    assert p.is_relative_to(OUT)
    assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],str(p)
with zipfile.ZipFile(OUT/'evidence/C1-R5-delivery.zip') as z:
    assert z.testzip() is None
    members=load(OUT/'ARCHIVE-MEMBERS.json')
    assert set(z.namelist())=={r['path'] for r in members}
    for r in members:
        data=z.read(r['path'])
        assert len(data)==r['bytes'] and hashlib.sha256(data).hexdigest()==r['sha256'],r['path']
rows=load(OUT/'COVERAGE-ROWS.json')
prior=load(OUT.parent/'C1-R4/followup-20261105-a1dca478/COVERAGE-ROWS.json')
assert len(rows)==134 and len({r['id'] for r in rows})==134
for a,b in zip(rows,prior):
    for key in ['id','owner','requiredAssertionsVerbatim','original']:
        assert a[key]==b[key],(a['id'],key)
delta=load(OUT/'INCREMENT-15.json')
prior_open=load(OUT.parent/'C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json')
assert len(delta)==15 and {r['id'] for r in delta}=={r['id'] for r in prior_open}
counts=dict(Counter(r['status'] for r in rows))
assert counts==load(OUT/'COUNTS.json')['after']
assert {r['id'] for r in load(OUT/'OPEN-ITEMS.json')}=={r['id'] for r in rows if r['status']!='FACT_LOCAL'}
print(json.dumps({'classification':'FACT','manifestMatched':len(manifest),'archiveMembersMatched':len(members),'zipCRC':True,'rows':134,'incrementRows':15,'counts':counts,'ownersAndOriginalClaimsUnchanged':True},ensure_ascii=False))
