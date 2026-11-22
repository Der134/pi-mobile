from run import *
import difflib,base64
R2=SHARED/'docs/pi-1.5-handoff/C1-R2'
def patch(name,rel,before,after):
 p=OUT/'patches'/name;p.parent.mkdir(exist_ok=True)
 p.write_bytes(''.join(difflib.unified_diff(before.decode().splitlines(True),after.decode().splitlines(True),fromfile='a/'+rel,tofile='b/'+rel)).encode())
 return p
before=(OUT/'upstream-types-r3/codemode-README.before.md').read_bytes();after=(OUT/'upstream-types-r3/codemode-README.after.md').read_bytes()
p=patch('C1-R3-upstream-codemode-readme.patch','packages/codemode/README.md',before,after)
dest=ROOT/'patch-validation-upstream-v2';(dest/'packages/codemode').mkdir(parents=True,exist_ok=False);(dest/'packages/codemode/README.md').write_bytes(before)
for action in ['check','apply']:
 r=run('upstream-doc-v2-'+action,['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(p)],dest);assert r['exitCode']==0
assert (dest/'packages/codemode/README.md').read_bytes()==after
# Minimal repair to the R2 bootstrap: npm archives are not all rooted at package/.
old=(R2/'scripts/bootstrap-r2.py').read_bytes();fixed=old.decode().replace("if member.name=='package':continue","if '/' not in member.name:continue").replace("member.name=member.name.removeprefix('package/');","member.name='/'.join(member.name.split('/')[1:]);")
assert fixed!=old.decode()
patch('C1-R3-bootstrap-archive-root.patch','scripts/bootstrap-r2.py',old,fixed.encode())
dest=ROOT/'patch-validation-bootstrap-v2';(dest/'scripts').mkdir(parents=True,exist_ok=False);(dest/'scripts/bootstrap-r2.py').write_bytes(old)
for action in ['check','apply']:
 r=run('bootstrap-repair-v2-'+action,['git','-c','core.autocrlf=false','apply']+(['--check'] if action=='check' else [])+[str(OUT/'patches/C1-R3-bootstrap-archive-root.patch')],dest);assert r['exitCode']==0
assert (dest/'scripts/bootstrap-r2.py').read_bytes()==fixed.encode()
for name in ['C1-R2-chat-reducer.patch','C1-R2-tests.patch','replay-input-guard.patch']:shutil.copyfile(R2/'patches'/name,OUT/'patches'/name)
shutil.copyfile(SHARED/'docs/pi-1.5-handoff/C1/patches/C1-v1-stable-partial-tool-results.patch',OUT/'patches/C1-v1-stable-partial-tool-results.patch')
save('PATCHES.json',[{'path':p.relative_to(OUT).as_posix(),'sha256':digest(p),'bytes':p.stat().st_size,'baseline':('fixed upstream f9a26365568127461c47a07a37dcb42c140a3ac5' if 'codemode-readme' in p.name else 'C1-R2 scripts/bootstrap-r2.py' if 'bootstrap' in p.name else 'unchanged carry-forward; see C1-R2 REPRO')} for p in sorted((OUT/'patches').iterdir())])
schema=json.loads((OUT/'reference-r3/schemas/models.schema.json').read_text())
provider=schema['properties']['providers']['patternProperties']['^.*$']['properties']
models=provider['models']['items'];models=models.get('anyOf',[models]);items=[]
def walk(node,pointer):
 if isinstance(node,dict):
  if 'properties' in node:
   for name,value in node['properties'].items():
    if pointer.startswith('/properties/providers'):items.append({'path':pointer+'/properties/'+name,'description':value.get('description')})
  for k,v in node.items():walk(v,pointer+'/'+k)
 elif isinstance(node,list):
  for i,v in enumerate(node):walk(v,pointer+'/'+str(i))
walk(schema,'')
assert all(provider[k].get('description') for k in ['name','api','baseUrl','apiKey','headers','oauth','authHeader'])
assert all(any(x['path'].endswith('/properties/'+k) and x['description'] for x in items) for k in ['id','name','api','reasoning','contextWindow','maxTokens'])
save('reference-r3/descriptions.json',{'assertedProviderFields':['name','api','baseUrl','apiKey','headers','oauth','authHeader'],'assertedModelFields':['id','name','api','reasoning','contextWindow','maxTokens'],'fields':items,'source':{'path':'reference-r3/schemas/models.schema.json','sha256':digest(OUT/'reference-r3/schemas/models.schema.json')}})
(OUT/'scripts').mkdir(exist_ok=True);(OUT/'types').mkdir(exist_ok=True)
for p in ROOT.iterdir():
 if p.is_file() and (('r3' in p.name and p.suffix in ['.py','.mjs','.ts']) or p.name in ['run.py','launch.py']):shutil.copyfile(p,OUT/'scripts'/p.name)
for p in (ROOT/'types').iterdir():
 if p.is_file() and ('r3' in p.name or p.name in ['sdk-negative.ts','tsconfig-sdk-negative.json']):shutil.copyfile(p,OUT/'types'/p.name)
for p in [ROOT/'audit-existing-r3.py']:
 r=run('existing-audit-r3',['python',str(p)],ROOT);assert r['exitCode']==0
print('patches and scripts prepared')
