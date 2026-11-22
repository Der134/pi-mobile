import base64,concurrent.futures,hashlib,io,json,re,subprocess,tarfile
from pathlib import Path
out=Path(__file__).resolve().parent
offline=Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\C2-R3-review\offline-lsp')
with tarfile.open(offline/'typescript-language-server-5.3.0.tgz','r:gz') as t: sm=json.load(t.extractfile('package/lib/cli.mjs.map'))
sources={name:content for name,content in zip(sm['sources'],sm.get('sourcesContent',[])) if content is not None}
rows=json.loads((out/'lsp-lock-candidates.json').read_text(encoding='utf-8'))
packages=out/'lsp-bundle-packages';packages.mkdir()
licenses=out/'lsp-bundle-licenses';licenses.mkdir()
def process(row):
 name=row['name'];version=row['version']
 url='https://registry.npmjs.org/'+name+'/-/'+name+'-'+version+'.tgz'
 dest=packages/(name+'-'+version+'.tgz')
 p=subprocess.run(['curl.exe','--fail','--location','--max-time','90','--output',str(dest),url],capture_output=True,timeout=100)
 item={**row,'url':url,'curl_exit':p.returncode,'stderr':p.stderr.decode(errors='replace')[-1000:]}
 if p.returncode!=0:return item
 data=dest.read_bytes(); integrity='sha512-'+base64.b64encode(hashlib.sha512(data).digest()).decode()
 item.update({'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'integrity_actual':integrity,'integrity_match':integrity==row['integrity']})
 if not item['integrity_match']:return item
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
  members={m.name:m for m in t.getmembers() if m.isfile()}
  pkg=json.load(t.extractfile(members['package/package.json']))
  item['license_declaration']=pkg.get('license')
  item['license_files']=[]
  for m in members.values():
   leaf=m.name.rsplit('/',1)[-1].lower()
   if leaf.startswith(('license','licence','notice','copying')) and m.size<1048576:
    data2=t.extractfile(m).read();target=licenses/(name+'@'+version)/m.name.removeprefix('package/')
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data2)
    item['license_files'].append({'path':str(target.relative_to(out)),'sha256':hashlib.sha256(data2).hexdigest()})
  matches=[]
  for path,source in sources.items():
   marker='/node_modules/'+name+'/'
   if marker not in path:continue
   rel=path.split(marker,1)[1]; member=members.get('package/'+rel)
   if member:
    body=t.extractfile(member).read()
    matches.append({'source':path,'matches':body==source.encode('utf-8')})
  item['source_comparisons']=matches
 return item
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex: result=list(ex.map(process,rows))
(out/'lsp-bundle-audit.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
for row in result:
 cmp=row.get('source_comparisons',[])
 print(row['name'],row['version'],'download',row['curl_exit'],'integrity',row.get('integrity_match'),'source-matches',sum(x['matches'] for x in cmp),'/',len(cmp),'licenses',len(row.get('license_files',[])),flush=True)
