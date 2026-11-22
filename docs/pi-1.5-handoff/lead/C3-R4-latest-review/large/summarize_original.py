from pathlib import Path
import collections,datetime,hashlib,json,re,xml.etree.ElementTree as ET

out=Path(__file__).resolve().parent
root=out.parents[4]
base=root/'docs/pi-1.5-handoff/C3-R4/final-v2/phone-recovery-and-cases'
rows=[json.loads(s) for s in (base/'server/requests.jsonl').read_text(encoding='utf8').splitlines()]
requests=[]
for index,row in enumerate(rows):
    response=row.get('response','')
    finishes=[];frames=0
    for line in response.splitlines():
        if line.startswith('data: ') and line!='data: [DONE]':
            frames+=1
            value=json.loads(line[6:])
            finishes.extend(c['finish_reason'] for c in value.get('choices',[]) if c.get('finish_reason') in ('stop','tool_calls','length','content_filter'))
    messages=row.get('body',{}).get('messages',[])
    requests.append({'index':index,'serial':row.get('serial'),'mode':row.get('mode') if row.get('mode') in ('abort','success','error','large','interrupt') else 'other','followup':row.get('followup'),'requestBytes':len(json.dumps(row.get('body',{})).encode()),'roleCounts':dict(collections.Counter(m.get('role') for m in messages)),'responseBytes':len(response.encode()),'sseDataFrames':frames,'finishReasons':finishes,'endsDone':response.endswith('data: [DONE]\n\n'),'hasExpectedFinalLarge':response.find('C1 final large')>=0})
pages=[]
for index in (0,15,29):
    path=base/f'large-result-{index}.xml'
    labels=[v for e in ET.parse(path).iter() for k,v in e.attrib.items() if k in ('text','content-desc')]
    cards=[v for v in labels if v.startswith('工具 c1_multi')]
    pages.append({'index':index,'xmlBytes':path.stat().st_size,'cardLabels':len(cards),'maxCardLabelChars':max(map(len,cards),default=0),'runningCards':sum('运行中' in v for v in cards),'runningSeconds':[m.group(1) for v in cards if (m:=re.search(r'运行中 · ([0-9.]+)s',v))],'hasFinalLarge':any('C1 final large' in v for v in labels),'mtimeUtc':datetime.datetime.fromtimestamp(path.stat().st_mtime,datetime.timezone.utc).isoformat()})
inputs={name:{'sha256':hashlib.sha256((base/name).read_bytes()).hexdigest(),'bytes':(base/name).stat().st_size,'mtimeUtc':datetime.datetime.fromtimestamp((base/name).stat().st_mtime,datetime.timezone.utc).isoformat()} for name in ('server/requests.jsonl','large-observation.json')}
large_followup=next(r for r in reversed(rows) if r.get('mode')=='large' and r.get('followup'))
actual_ids=[m.get('tool_call_id') for m in large_followup['body']['messages'] if m.get('role')=='tool'][-3:]
large_initial=next(r for r in rows if r.get('mode')=='large' and not r.get('followup'))
expected_ids=[]
for line in large_initial['response'].splitlines():
    if line.startswith('data: ') and line!='data: [DONE]':
        for choice in json.loads(line[6:]).get('choices',[]):
            expected_ids.extend(t['id'] for t in choice.get('delta',{}).get('tool_calls',[]) if 'id' in t)
assert all(re.fullmatch(r'c1-r2-\d+-[ABC]',value) for value in actual_ids+expected_ids)
result={'classification':'FACT','scope':'whitelist metadata only; filesystem mtime is a timing clue, not protocol timestamp proof','inputs':inputs,'requests':requests,'pages':pages,'largeFollowupToolIds':{'actual':actual_ids,'expected':expected_ids,'match':set(actual_ids)==set(expected_ids)}}
(out/'original-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'requestCount':len(requests),'largeRequests':[r for r in requests if r['mode']=='large'],'pages':pages},ensure_ascii=False,indent=2))
