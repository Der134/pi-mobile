import hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;R5=OUT.parent;BASE=R5.parent
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def entry(p):return {'path':p.relative_to(BASE).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
def write(n,d):(OUT/n).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
p=BASE/'C3-R4/pixel-probe.json';probe=read(p);source=Path(probe['source']);screen=Path(probe['screen'])
assert sha(source)==probe['source_sha256'] and sha(screen)==probe['screen_sha256'] and len(probe['samples'])==7
write('PIXEL-NOTE.json',{'classification':'FACT','probe':entry(p),'source':entry(source),'screen':entry(screen),'samples':7,'sourceAndScreenshotHashesMatched':True,'referenceResamplingAssumption':probe['reference_resampling_assumption'],'imageRectangleClassification':'ASSUMPTION','alphaCompositionClassification':'ASSUMPTION','sampleValuesIndependentlyRecomputed':False,'pixelIdentityOrDefectClaimed':False,'closedRows':[],'remaining':'002/039 full pixel pipeline and cold/warm cache workload remain UNKNOWN'})
inputs=read(OUT/'INPUTS.json');seen={r['path'] for r in inputs}
for f in [p,source,screen]:
    row=entry(f)
    if row['path'] not in seen:inputs.append(row)
write('INPUTS.json',inputs)
manifest=[{'path':f.relative_to(OUT).as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(OUT.rglob('*')) if f.is_file() and f.name not in ['SHA256.json','VERIFY.json']]
write('SHA256.json',manifest);assert all(sha(OUT/r['path'])==r['sha256'] for r in manifest)
verify=read(OUT/'VERIFY.json');verify.update(manifestMatched=len(manifest),newEvidenceInputsHashed=len(inputs),pixelSamplesReceived=7,pixelSourceHashesMatched=True,manifestSha256=sha(OUT/'SHA256.json'));write('VERIFY.json',verify)
print(json.dumps({'manifestMatched':len(manifest),'pixelSamples':7,'pixelHashInputsMatched':True,'statusChanges':0}))
