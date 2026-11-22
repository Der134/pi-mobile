import pathlib,json,hashlib,base64
d=pathlib.Path(__file__).parent/'phone-c1-manual'
records=[json.loads(x) for x in (d/'server/requests.jsonl').read_text(encoding='utf8').splitlines()]
results=[]
def summarize_content(value):
 if isinstance(value,str):return {'text':value[:300],'bytes':len(value.encode())}
 if isinstance(value,list):
  return [summarize_content(x) for x in value]
 if isinstance(value,dict):
  result={'type':value.get('type')}
  if 'text' in value:result['text']=str(value['text'])[:300]
  for key in ('image_url','data'):
   if key in value:
    raw=value[key]
    if isinstance(raw,dict):raw=raw.get('url','')
    if isinstance(raw,str) and ',' in raw and raw.startswith('data:'):raw=raw.split(',',1)[1]
    if isinstance(raw,str):
     try:blob=base64.b64decode(raw,validate=True);result['image_sha256']=hashlib.sha256(blob).hexdigest();result['image_bytes']=len(blob)
     except Exception:result['image_field_present']=True
  return result
 return {'type':str(type(value))}
for record in records:
 messages=record['body'].get('messages',[])
 tools=[]
 for m in messages:
  if m.get('role')=='tool':tools.append({'id':m.get('tool_call_id'),'content':summarize_content(m.get('content'))})
 results.append({'serial':record['serial'],'mode':record['mode'],'followup':record['followup'],'model':record['body'].get('model'),'tool_results':tools,'messages':len(messages)})
(d/'server-observations.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(results,ensure_ascii=False))
