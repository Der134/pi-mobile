import hashlib,json,zipfile
from pathlib import Path
OUT=Path(__file__).resolve().parent
BASE=OUT.parent
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
frozen=load(BASE/'C3-R4/final/frozen.json')
archive=BASE/'C3-R4/final/candidate-source.zip'
actual=sha(archive)
assert actual==frozen['sha256']
source=load(BASE/'C3-R4/final-checks/source-before.json')
old={r['path']:r for r in load(BASE/'C3-R3/final-ui/source-before.json')}
seven=load(BASE/'C1-R4/followup-20261105-a1dca478/SEVEN-FILES.json')
record={'classification':'FACT','sourceArchive':str(archive),'sourceArchiveSha256':actual,'entries':len(source),'matches':0,'mismatches':[],'changesFromPriorFinalUi':[],'C1Seven':[],'assets':[],'claim':'C3 concurrent frozen candidate binding only; no device acceptance inferred'}
prior_zip=zipfile.ZipFile(BASE/'C3-R3/final-ui/candidate-source.zip')
with zipfile.ZipFile(archive) as z:
    for r in source:
        data=z.read(r['path']); h=hashlib.sha256(data).hexdigest()
        if h==r['sha256'] and len(data)==r['bytes']:record['matches']+=1
        else:record['mismatches'].append({'path':r['path'],'expectedSha256':r['sha256'],'actualSha256':h,'expectedBytes':r['bytes'],'actualBytes':len(data)})
        if r['path'] not in old or old[r['path']]['sha256']!=h:
            record['changesFromPriorFinalUi'].append({'path':r['path'],'before':old.get(r['path'],{}).get('sha256'),'after':h})
    for r in seven:
        h=hashlib.sha256(z.read(r['path'])).hexdigest()
        record['C1Seven'].append({'path':r['path'],'priorC1Sha256':r['actualSha256'],'currentSha256':h,'unchanged':h==r['actualSha256']})
    for r in load(BASE/'C1-R4/ASSETS.json'):
        data=z.read(r['path']); h=hashlib.sha256(data).hexdigest()
        prior_data=prior_zip.read(r['path'])
        item={'path':r['path'],'bytes':len(data),'sha256':h,'matchesC1Bytes':h==r['sha256'],'priorC3Sha256':hashlib.sha256(prior_data).hexdigest(),'matchesPriorC3Bytes':data==prior_data}
        if h!=r['sha256']:
            item.update(C1ExpectedSha256=r['sha256'],crlfToLfSha256=hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest(),crlfToLfMatchesC1=hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()==r['sha256'])
        record['assets'].append(item)
prior_zip.close()
apk=BASE/'C3-R4/final/pipocket-C3-R4-debug.apk'
binding=load(BASE/'C3-R4/final/apk-binding.json')
record['apk']={'path':str(apk),'bytes':apk.stat().st_size,'sha256':sha(apk),'expectedSha256':binding['sha256'],'matches':sha(apk)==binding['sha256']}
with zipfile.ZipFile(apk) as z:
    record['apk']['zipCRC']=z.testzip() is None
    record['apk']['piTgzSha256']=hashlib.sha256(z.read('assets/flutter_assets/assets/engine/pi.tgz')).hexdigest()
record['checks']=load(BASE/'C3-R4/final-checks/final-result.json')
record['checkLogs']=[{'path':'C3-R4/final-checks/'+n,'sha256':sha(BASE/'C3-R4/final-checks'/n)} for n in ['analyze.stdout','logic.stdout','runtime.stdout','source-drift.json','final-result.json']]
(OUT/'C3-R4-LATEST-BINDING.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({k:record[k] for k in ['entries','matches','mismatches','changesFromPriorFinalUi']},ensure_ascii=False))
assert not record['mismatches'] and all(r['matchesPriorC3Bytes'] for r in record['assets'])
assert record['apk']['matches'] and record['apk']['zipCRC']
