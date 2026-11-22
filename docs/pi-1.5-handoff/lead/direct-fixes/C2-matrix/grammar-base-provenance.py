from pathlib import Path
import base64,concurrent.futures,hashlib,io,json,re,tarfile,urllib.request

out=Path(__file__).resolve().parent
sources=out/'grammar-sources'
sha=lambda b:hashlib.sha256(b).hexdigest()
def get(url):
 with urllib.request.urlopen(url,timeout=40) as r:
  assert r.status==200
  return r.read()

meta=json.loads((sources/'tree-sitter-wasms-0.1.13.metadata.json').read_text())
base=get(meta['dist']['tarball'])
assert base64.b64encode(hashlib.sha512(base).digest()).decode()==meta['dist']['integrity'].split('-',1)[1]
assert sha(base)=='66a54a9bbb2685e8f61b458cef1474db54e72979ee2de168e8b602b562350dd0'
work=Path(json.loads((out/'temporary-root.json').read_text())['root'])
grammars=work/'candidate/package/npm/node_modules/pi-lens/grammars'
lock=(sources/'tree-sitter-wasms-pnpm-lock.yaml').read_text()
names=['css','go','html','java','javascript','json','python','rust','tsx','typescript']
with tarfile.open(fileobj=io.BytesIO(base)) as t:
 base_notice=t.extractfile('package/LICENSE').read()
 (sources/'tree-sitter-wasms-LICENSE').write_bytes(base_notice)
 binary=[]
 for lang in names:
  name='tree-sitter-'+lang+'.wasm'
  b=t.extractfile('package/out/'+name).read()
  assert b==(grammars/name).read_bytes()
  package='tree-sitter-typescript' if lang=='tsx' else 'tree-sitter-'+lang
  version=re.search(r'^  '+re.escape(package)+r':\n    specifier:.*\n    version: ([^\n]+)',lock,re.M)[1]
  binary.append({'grammar':name,'sha256':sha(b),'publishedPackageByteMatch':True,'lockedSourcePackage':package,'lockedSourceVersion':version})

def fetch(spec):
 name,version=spec
 url='https://registry.npmjs.org/'+name+'/'+version
 data=get(url);m=json.loads(data)
 (sources/(name+'-'+version+'.metadata.json')).write_bytes(data)
 arc=get(m['dist']['tarball'])
 alg,value=m['dist']['integrity'].split('-',1)
 assert base64.b64encode(hashlib.new(alg,arc).digest()).decode()==value
 notices=[]
 with tarfile.open(fileobj=io.BytesIO(arc)) as t:
  for item in t.getmembers():
   p=Path(item.name)
   if item.isfile() and len(p.parts)==2 and re.match(r'^(LICENSE|NOTICE|COPYING|COPYRIGHT)',p.name,re.I):
    text=t.extractfile(item).read();dest=name+'-'+version+'.'+p.name
    (sources/dest).write_bytes(text)
    notices.append({'archivePath':item.name,'saved':dest,'sha256':sha(text)})
 assert notices,name+' has no original notices'
 return {'name':name,'version':version,'metadataUrl':url,'tarballUrl':m['dist']['tarball'],'archiveSha256':sha(arc),'registryIntegrityMatched':True,'gitHead':m.get('gitHead'),'licenseDeclaration':m.get('license'),'repository':m.get('repository'),'notices':notices}

specs=sorted(set((r['lockedSourcePackage'],r['lockedSourceVersion']) for r in binary))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 packages=list(pool.map(fetch,specs))
result={'scope':'Exact WASM bytes matched to published tree-sitter-wasms 0.1.13. Source versions follow its published gitHead lock and build mapping; no reproducible WASM rebuild or legal approval claimed.','bundleMetadataUrl':'https://registry.npmjs.org/tree-sitter-wasms/0.1.13','bundleSha256':sha(base),'bundleIntegrityMatched':True,'bundleGitHead':meta['gitHead'],'lockUrl':'https://raw.githubusercontent.com/Gregoor/tree-sitter-wasms/'+meta['gitHead']+'/pnpm-lock.yaml','lockSha256':sha(lock.encode()),'buildUrl':'https://raw.githubusercontent.com/Gregoor/tree-sitter-wasms/'+meta['gitHead']+'/build.ts','buildSha256':sha((sources/'tree-sitter-wasms-build.ts').read_bytes()),'bundleLicenseDeclaration':meta['license'],'bundleLicenseSha256':sha(base_notice),'grammars':binary,'sourcePackages':packages}
(out/'GRAMMAR-BASE-PROVENANCE.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({'grammars':len(binary),'sourcePackages':len(packages),'notices':sum(len(p['notices']) for p in packages)}))
