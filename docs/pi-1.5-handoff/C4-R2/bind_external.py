import hashlib,json
from pathlib import Path
out=Path(__file__).resolve().parent
prior=json.loads((out.parent/'C4-R1/editor-audit/EXECUTION.json').read_text(encoding='utf8'))
server=Path(prior['command'][1]);app=server.parents[5]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for path,key in [(server,'serverSha256'),(app/'package.json','appPackageJsonSha256'),(app/'product.json','productJsonSha256')]:
    actual=sha(path);assert actual==prior[key]
    rows.append({'path':str(path),'sha256':actual,'matchesCapturedR1Execution':True})
assert json.loads((app/'package.json').read_text(encoding='utf8'))['version']==prior['installedVersion']
(out/'EXTERNAL-CONSUMER-BINDING.json').write_text(json.dumps({'classification':'FACT','files':rows,'version':prior['installedVersion'],
    'scope':'R1 actual language-service execution is reused with unchanged binary and fixed schema; no GUI hover or new LSP execution claimed'},indent=2),encoding='utf8')
print('BOUND unchanged installed language service',prior['installedVersion'])
