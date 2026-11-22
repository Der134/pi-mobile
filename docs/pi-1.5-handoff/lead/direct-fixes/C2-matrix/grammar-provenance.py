from pathlib import Path
import base64,hashlib,io,json,tarfile,urllib.request

out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(json.loads((out/'temporary-root.json').read_text())['root'])
dest=out/'grammar-sources';dest.mkdir(exist_ok=True)
grammar=work/'candidate/package/npm/node_modules/pi-lens/grammars'
specs=[('tree-sitter-bash','0.25.1','tree-sitter-bash.wasm'),('@tree-sitter-grammars/tree-sitter-yaml','0.7.1','tree-sitter-yaml.wasm')]
results=[]
for name,version,filename in specs:
    url='https://registry.npmjs.org/'+name.replace('/','%2F')+'/'+version
    with urllib.request.urlopen(url,timeout=45) as response:metadata=response.read();status=response.status
    meta=json.loads(metadata)
    (dest/(filename+'.npm.json')).write_bytes(metadata)
    with urllib.request.urlopen(meta['dist']['tarball'],timeout=60) as response:blob=response.read()
    integrity='sha512-'+base64.b64encode(hashlib.sha512(blob).digest()).decode()
    assert integrity==meta['dist']['integrity']
    (dest/(filename+'.package.tgz')).write_bytes(blob)
    with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as archive:
        members={m.name:m for m in archive if m.isfile()}
        candidates=[n for n in members if n.endswith('/'+filename)]
        assert len(candidates)==1,candidates
        binary=archive.extractfile(members[candidates[0]]).read()
        original=(grammar/filename).read_bytes()
        assert binary==original,(filename,hashlib.sha256(binary).hexdigest(),hashlib.sha256(original).hexdigest())
        notices=[]
        for n,m in members.items():
            if n.count('/')==1 and any(k in Path(n).name.lower() for k in ['license','notice','copying','copyright']):
                data=archive.extractfile(m).read();saved=filename+'.'+Path(n).name
                (dest/saved).write_bytes(data)
                notices.append({'path':n,'saved':saved,'sha256':hashlib.sha256(data).hexdigest()})
        assert notices
    results.append({'name':name,'version':version,'metadataUrl':url,'metadataStatus':status,'tarballUrl':meta['dist']['tarball'],'integrityMatched':True,'archiveSha256':hashlib.sha256(blob).hexdigest(),'grammar':filename,'grammarSha256':hashlib.sha256(binary).hexdigest(),'candidateByteMatch':True,'gitHead':meta.get('gitHead'),'repository':meta.get('repository'),'licenseDeclaration':meta.get('license'),'notices':notices})
(out/'GRAMMAR-PROVENANCE.json').write_text(json.dumps({'scope':'exact published-package identity and included notice texts; not a legal approval','results':results},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps([{k:r[k] for k in ['name','version','candidateByteMatch','grammarSha256','licenseDeclaration']} for r in results]))
