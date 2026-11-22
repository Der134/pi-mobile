import hashlib,json,pathlib,re,tarfile,zipfile

ROOT=pathlib.Path(__file__).resolve().parents[4]
OUT=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def record(p):
    b=p.read_bytes();return {'path':p.relative_to(ROOT).as_posix(),'bytes':len(b),'sha256':sha(b)}
def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def save(rel,b):
    p=OUT/'sources'/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
archives={
 'official':ROOT/'docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz',
 'engine':ROOT/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz',
 'six':ROOT/'docs/pi-1.5-handoff/C1/fixtures/w1-fixed-npm.tar.gz',
}
pat=re.compile(r'pi-schema|contentMediaType|contentEncoding|\$vocabulary|formatAssertion|formats:|draft:')
six=['pi-web-access','@juicesharp/rpiv-ask-user-question','@juicesharp/rpiv-todo','pi-lens','pi-powerline-footer','pi-subagents']
data={};hits=[];files=[];schema_files=[]
for kind,p in archives.items():
 with tarfile.open(p) as t:
  for m in t:
   if not m.isfile():continue
   n=m.name
   if not n.endswith(('.ts','.js','.json','.md')) or n.endswith(('.map','.d.ts')):continue
   selected=False
   if kind=='official':
    selected=('/packages/schema/' in n and n.endswith(('README.md','CHANGELOG.md','package.json','conformance.test.ts','src/types.ts','src/compiler.ts','src/index.ts','src/resolver.ts','src/validator.ts'))) or ('/packages/' in n and '/src/' in n and '/schema/' not in n)
   elif kind=='engine':selected=('/node_modules/' not in n and n.startswith(('pi-apk/dist/','./pi-apk/dist/'))) or any('/node_modules/@earendil-works/'+pkg+'/dist/' in n for pkg in ['pi-ai','pi-schema'])
   else:
    n=n.removeprefix('./')
    selected=any(n.startswith('node_modules/'+pkg+'/') and '/node_modules/' not in n[len('node_modules/'+pkg+'/'):] for pkg in six)
   if not selected:continue
   b=t.extractfile(m).read();txt=b.decode('utf8',errors='replace');lines=txt.splitlines()
   row={'archive':kind,'member':m.name,'bytes':len(b),'sha256':sha(b)};files.append(row)
   found=[{'line':i,'text':l} for i,l in enumerate(lines,1) if pat.search(l)]
   if found:hits.append({**row,'matches':found})
   if kind=='official' and '/packages/schema/' in n:
    rel=n.split('/packages/',1)[1];save('official/packages/'+rel,b)
   if kind=='official' and (found or n.endswith(('/agent-loop.ts','/core/model-config.ts'))):
    rel=n.split('/packages/',1)[1];save('official/packages/'+rel,b)
   if kind=='six' and (found or n.endswith('/package.json')):save('six/'+n,b)
   if kind=='six' and ('schema' in n.lower() or found or n.endswith(('/index.ts','/structured-output.js','/mcp-tool-definitions.ts')) or 'Type.Object(' in txt or 'registerTool(' in txt):
    schema_files.append({**row,'matches':found});save('six/'+n,b)
   data[kind+':'+m.name]=txt
appzip=ROOT/'docs/pi-1.5-handoff/C3-R3/final-ui/candidate-source.zip'
apphits=[];appfiles=[]
with zipfile.ZipFile(appzip) as z:
 for n in z.namelist():
  if not n.startswith('app/lib/') or not n.endswith('.dart'):continue
  b=z.read(n);txt=b.decode('utf8');appfiles.append({'member':n,'bytes':len(b),'sha256':sha(b)});found=[{'line':i,'text':l} for i,l in enumerate(txt.splitlines(),1) if pat.search(l)]
  if found:apphits.append({'member':n,'matches':found})
  if n.endswith(('settings_manager.dart','provider_card.dart','providers.dart','model_cache.dart','model_catalog.dart')):save('app/'+n,b)
dump(OUT/'SCAN.json',{'archives':[record(p) for p in archives.values()]+[record(appzip)],'pattern':pat.pattern,'scope':'fixed official production source, fixed engine own dist and pi-ai/pi-schema dependency dist, six package own source (exclude nested node_modules); C3-R3 final-ui bound App lib (not newer C3-R4)','files':files,'hits':hits,'sixSchemaFiles':schema_files,'appFiles':appfiles,'appHits':apphits,'sixPackages':six})
bound=ROOT/'docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/schema-boundaries/result.json'
v=json.loads(bound.read_text(encoding='utf8'));assert len(v['results'])==9
assert all(x['expectedByOfficialSuite']!=x['actual'] for x in v['results'])
dump(OUT/'KNOWN-DIFFERENCES.json',v)
inputs=[ROOT/p for p in ['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-handoff/C1-R4/REPORT.md','docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/REPORT.md','docs/pi-1.5-handoff/lead/C1-R4-review/REVIEW.md','docs/pi-1.5-handoff/lead/C1-R4-review/REMAINING-15.md']]+list(archives.values())+[bound]
dump(OUT/'INPUTS.json',[record(p) for p in inputs]+[record(appzip)])
six_audit=[]
exact=re.compile(r'contentMediaType|contentEncoding|\$vocabulary|\$schema|\$ref|TypeCompiler|fromJsonSchema|fromJSONSchema|typebox/compile|typebox/value|validateToolArguments')
for pkg in six:
 own=[(k,v) for k,v in data.items() if k.startswith('six:node_modules/'+pkg+'/')]
 rows=[]
 for k,txt in own:
  found=[{'line':i,'text':l[:500]} for i,l in enumerate(txt.splitlines(),1) if exact.search(l)]
  if found:rows.append({'member':k[4:],'matches':found})
 six_audit.append({'package':pkg,'ownTextFileCount':len(own),'matches':rows})
dump(OUT/'SIX-KEYWORD-AUDIT.json',{'pattern':exact.pattern,'rows':six_audit,'interpretation':'literal source inventory only; no runtime proof or claim of never using dynamic schemas'})
expected={r['path']:r['sha256'] for r in json.loads((ROOT/'docs/pi-1.5-handoff/C1/w1-dependencies.json').read_text(encoding='utf8'))}
checks=[{'path':r['member'],'expected':expected.get(r['member']),'actual':r['sha256'],'match':expected.get(r['member'])==r['sha256']} for r in files if r['archive']=='six']
assert all(x['match'] for x in checks)
dump(OUT/'SIX-INPUT-CHECK.json',{'sourceManifest':record(ROOT/'docs/pi-1.5-handoff/C1/w1-dependencies.json'),'checks':checks,'allMatch':True})
print(json.dumps({'files':len(files),'hits':len(hits),'appFiles':len(appfiles),'appHits':len(apphits),'knownMismatches':len(v['results'])}))
