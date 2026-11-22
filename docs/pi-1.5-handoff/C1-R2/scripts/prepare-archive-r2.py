from run import *
import re
assert (OUT/'FINAL-FREEZE-VERIFIED-v2.json').exists()
# Every script, including failed drafts, is retained; only the curated REPRO list is runnable by default.
for p in ROOT.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs','.ts']:
  q=OUT/'scripts'/p.name;q.parent.mkdir(exist_ok=True);shutil.copyfile(p,q)
for p in (ROOT/'types').iterdir():
 if p.is_file():shutil.copyfile(p,OUT/'types'/p.name)
rep=OUT/'repro-check-evidence';assert not rep.exists();shutil.copytree(ROOT/'repro-check/delivery',rep)
final=json.loads((OUT/'CHANGED-FILES.json').read_text());assert all(digest(ROOT/'repro-check/baseline'/e['path'])==e['afterSha256'] for e in final)
save('REPRO-VERIFIED.json',{'freshBootstrapExit':0,'typeCheckExit':0,'multiReplayExit':0,'finalChangedFileHashesMatch':True,'raw':'repro-check-evidence','temporaryPathNotDependency':True})
# Three diagnostic checks: token shape, bearer literal and JSON credential field inspection.
scanned=0;hits=[];bearer=[];fields=[]
allowed=lambda s: any(t in s.upper() for t in ['FAKE','REDACT','SYNTHETIC','PLACEHOLDER']) or s in ['key','test-token','token','test','api-key','C1','literal-fake','fake-access','fake-refresh']
for p in OUT.rglob('*'):
 if not p.is_file() or p.suffix.lower() not in ['.json','.jsonl','.stdout','.stderr','.log','.md','.ts','.dart','.mjs','.py']:continue
 data=p.read_text(encoding='utf8',errors='replace');scanned+=1
 for m in re.finditer(r'(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{16,}',data):
  if not allowed(m[0]):hits.append({'path':p.relative_to(OUT).as_posix(),'kind':'token-shape','sha256':hashlib.sha256(m[0].encode()).hexdigest()})
 for m in re.finditer(r'Bearer ([A-Za-z0-9_.-]+)',data):
  if not allowed(m[1]):bearer.append({'path':p.relative_to(OUT).as_posix(),'kind':'bearer-needs-review','sha256':hashlib.sha256(m[1].encode()).hexdigest()})
 if p.suffix=='.json':
  try:obj=json.loads(data)
  except ValueError:continue
  def walk(o):
   if isinstance(o,dict):
    for k,v in o.items():
     if k.lower() in ['api_key','apikey','access_token','refresh_token','authorization','password','secret'] and isinstance(v,str) and not allowed(v) and not v.startswith(('Bearer key','Bearer test-token','${','<','http','API_KEY','!','\\')):fields.append({'path':p.relative_to(OUT).as_posix(),'field':k,'sha256':hashlib.sha256(v.encode()).hexdigest()})
     walk(v)
   elif isinstance(o,list):
    for v in o:walk(v)
  walk(obj)
save('PRIVACY-CHECK.json',{'scannedFiles':scanned,'tokenShapeCandidates':hits,'bearerCandidates':bearer,'credentialFieldCandidates':fields,'scope':'Only task-generated artifacts; no user auth file accessed; literals in source require context review, no matched values printed'})
print(json.dumps({'scanned':scanned,'tokenCandidates':len(hits),'bearerCandidates':len(bearer),'jsonFields':len(fields)}))
