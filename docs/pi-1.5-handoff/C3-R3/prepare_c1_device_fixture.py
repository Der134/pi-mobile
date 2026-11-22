import pathlib,json,hashlib
out=pathlib.Path(__file__).parent;hand=out.parent;c1=hand/'C1-R2'/'c3'
dst=out/'c1-device-fixture';dst.mkdir(exist_ok=False)
src=(c1/'extension.ts').read_text(encoding='utf8')
model=json.loads((c1/'models.fixture.json').read_text(encoding='utf8'))['providers']['probe-c1-r2']
if model['baseUrl']!='http://127.0.0.1:18765/v1' or model['apiKey']!='C1-R2-FAKE-ONLY':raise RuntimeError('unexpected provider fixture')
declaration=" pi.registerProvider('probe-c1-r2', "+json.dumps(model,ensure_ascii=False)+");\n"
s=src.replace('export default function(pi:any){','export default function(pi:any){\n'+declaration)
s=s.replace("fs.readFileSync(process.env.C1_MULTI_IMAGE!)","fs.readFileSync(process.env.C1_MULTI_IMAGE ?? (process.env.HOME + '/probe-c1-r2-image.png'))")
if s==src or 'registerProvider' not in s:raise RuntimeError('failed derivation')
(dst/'probe-c1-r2.ts').write_text(s,encoding='utf8')
for name in ('image.png','faux-server.mjs','models.fixture.json'):
 (dst/name).write_bytes((c1/name).read_bytes())
rows=[]
for p in sorted(dst.iterdir()):
 rows.append({'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})
(out/'c1-device-fixture-hashes.json').write_text(json.dumps(rows,indent=2),encoding='utf8')
(out/'c1-device-fixture-notes.md').write_text('Derived test-only extension registers the same zero-cost fixture provider without editing models.json; the original tool logic is unchanged except for a fallback isolated debug-app image path. Model selection must use app UI/SettingsManager. No user credentials. Device execution not yet validated.\n',encoding='utf8')
print('fixture prepared; not yet executed')
