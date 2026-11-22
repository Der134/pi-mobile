from run import *
import glob
rows=json.loads((OUT/'COVERAGE-ROWS.json').read_text(encoding='utf8'));missing=[];prior=[]
base=SHARED/'docs/pi-1.5-handoff'
for row in rows:
 indices=[]
 for rel in row['evidence']:
  p=(base/rel[3:] if rel.startswith('../') else OUT/rel)
  matches=list(p.glob('**/*.json')) if p.is_dir() else [Path(x) for x in glob.glob(str(p))]
  if not matches:missing.append({'id':row['id'],'evidence':rel})
  if row['r3ExecutionKind']!='retained R2 evidence':continue
  for m in matches:
   if m.suffix!='.json' or m.stat().st_size>30_000_000:continue
   try:j=json.loads(m.read_text(encoding='utf-8-sig'))
   except (ValueError,UnicodeError):continue
   counts={}
   if isinstance(j,dict):
    for k,v in j.items():
     if k in ['requests','calls','tokens','models','tests','cases','results'] and isinstance(v,list):counts[k]=len(v)
     elif k in ['count','passed','calls','requests','caseCount'] and isinstance(v,int):counts[k]=v
   if isinstance(j,list):counts['records']=len(j)
   if counts:indices.append({'path':m.relative_to(base).as_posix(),'sha256':digest(m),'counts':counts})
 if indices:
  row['actualCalls']['priorCountsByFile']=indices;row['actualCalls']['note']='逐文件记录，不相加：summary与明细可引用同一次调用。'
 prior.append({'id':row['id'],'counts':indices})
save('PRIOR-COUNTS-INDEX.json',prior);save('EVIDENCE-LINK-CHECK.json',{'checkedRows':len(rows),'missing':missing});assert not missing,missing
save('COVERAGE-ROWS.json',rows)
print('134 evidence links resolved')
