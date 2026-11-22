import hashlib,io,json,tarfile,zipfile
from pathlib import Path
OUT=Path(__file__).resolve().parent;R5=OUT.parent;BASE=R5.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=BASE/'C3-R4/cache-source.json';audit=read(p);archive=BASE/'C3-R4/final-v2/candidate-source.zip'
assert sha(archive)==audit['archive_sha256']
checks=[]
with zipfile.ZipFile(archive) as z:
    asset=z.read('app/assets/engine/pi.tgz');assert hashlib.sha256(asset).hexdigest()==audit['asset_sha256']
    with tarfile.open(fileobj=io.BytesIO(asset),mode='r:gz') as t:
        for r in audit['files']:
            data=z.read(r['path']) if r['path'].startswith('app/') else t.extractfile(r['path']).read()
            assert hashlib.sha256(data).hexdigest()==r['sha256'],r['path']
            lines=data.decode('utf-8-sig').splitlines()
            for excerpt in r['excerpts']:assert lines[excerpt['line']-1]==excerpt['text'],(r['path'],excerpt['line'])
            checks.append({'path':r['path'],'sha256':r['sha256'],'excerptsMatched':len(r['excerpts'])})
write('CACHE-NOTE.json',{'classification':'FACT','source':{'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)},'archiveSha256':audit['archive_sha256'],'assetSha256':audit['asset_sha256'],'fileChecks':checks,'allSourceHashesAndLineExcerptsMatched':True,'scope':'static implementation only: pi-tui rendered text/width and weak token caches; Flutter parseMarkdown/highlightLine; chat list dirty cache; EngineService RPC launch','mobilePiTuiCacheConsumption':'UNKNOWN: no dynamic evidence follows from static cache existence','coldWarmWorkload':'UNKNOWN','statusChanges':0,'newDeviceOrRuntimeExecutions':0})
inputs=read(OUT/'INPUTS.json');row={'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
if row['path'] not in {r['path'] for r in inputs}:inputs.append(row)
write('INPUTS.json',inputs)
manifest=[{'path':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(OUT.rglob('*')) if f.is_file() and f.name not in ['SHA256.json','VERIFY.json']];write('SHA256.json',manifest)
assert all(sha(OUT/r['path'])==r['sha256'] for r in manifest)
verify=read(OUT/'VERIFY.json');verify.update(manifestMatched=len(manifest),newEvidenceInputsHashed=len(inputs),cacheSourceFilesMatched=len(checks),cacheExcerptLinesMatched=sum(r['excerptsMatched'] for r in checks),manifestSha256=sha(OUT/'SHA256.json'));write('VERIFY.json',verify)
print(json.dumps({'filesMatched':len(checks),'excerptLinesMatched':sum(r['excerptsMatched'] for r in checks),'runtimeClaimsAdded':0,'statusChanges':0}))
