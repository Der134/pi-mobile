"""Freeze fixed source and expected fake fixtures; does not operate any device."""
from pathlib import Path
import copy
import hashlib
import json
import zipfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
ARCHIVE=ROOT/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
SCHEMA=ROOT/'docs/pi-1.5-handoff/C1-R5/consumers/sources/official/models.schema.json'
sha=lambda raw:hashlib.sha256(raw).hexdigest()
assert sha(ARCHIVE.read_bytes())=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
assert sha(SCHEMA.read_bytes())=='c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75'
files=['app/lib/ui/providers_page.dart','app/lib/settings_manager.dart','app/lib/providers.dart','app/lib/settings_page.dart','app/lib/config_store.dart']
ranges={'app/lib/ui/providers_page.dart':[(140,178),(195,213),(239,253),(261,293),(333,405)],
        'app/lib/settings_manager.dart':[(286,312),(320,373)],
        'app/lib/providers.dart':[(32,35)],'app/lib/settings_page.dart':[(1161,1170)],
        'app/lib/config_store.dart':[(12,63)]}
sources=[];excerpts=[]
with zipfile.ZipFile(ARCHIVE) as archive:
    for member in files:
        raw=archive.read(member)
        dest=OUT/'sources'/member;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        sources.append({'member':member,'bytes':len(raw),'sha256':sha(raw)})
        lines=raw.decode('utf8').splitlines()
        for start,end in ranges[member]:
            excerpts.append({'member':member,'start':start,'end':end,'lines':[{'line':i,'text':lines[i-1]} for i in range(start,end+1)]})
dest=OUT/'sources/models.schema.json';dest.write_bytes(SCHEMA.read_bytes())
seed=json.loads((OUT/'models.seed.json').read_text(encoding='utf8'))
saved=copy.deepcopy(seed);saved['providers']['openai']['baseUrl']='http://127.0.0.1:1/c4-r2-ui'
cleared=copy.deepcopy(seed);del cleared['providers']['openai']['baseUrl']
for stage,fixture in [('saved',saved),('cleared',cleared)]:
    (OUT/f'models.expected-{stage}.json').write_text(json.dumps(fixture,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(OUT/'SOURCE-BINDING.json').write_text(json.dumps({'classification':'FACT','sourceArchive':str(ARCHIVE.relative_to(ROOT)).replace('\\','/'),
    'sourceArchiveSha256':sha(ARCHIVE.read_bytes()),'schemaSha256':sha(SCHEMA.read_bytes()),'schemaSourceCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5',
    'files':sources,'deviceActions':0,'realUserConfigReads':0,'productChanges':0},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
(OUT/'SOURCE-EXCERPTS.json').write_text(json.dumps(excerpts,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'classification':'FACT','provider':'openai','sourceFiles':len(sources),'expectedFixturesPrepared':2,'deviceActions':0}))
