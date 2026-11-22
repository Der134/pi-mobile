import pathlib,json,collections,hashlib,base64,sys
out=pathlib.Path(__file__).parent
name=sys.argv[1] if len(sys.argv)>1 else 'phone-c1-trace-success'
if not name.startswith('phone-c1-trace-'):raise SystemExit('invalid case')
d=out/name;p=d/'engine-rpc-trace.jsonl'
rows=[json.loads(x) for x in p.read_text(encoding='utf8').splitlines() if x.strip()]
rpc={};tools={};events=collections.Counter();errors=[]
def content(value):
 if not isinstance(value,dict):return None
 result={'texts':[],'images':[]}
 for item in value.get('content',[]):
  if item.get('type')=='text':result['texts'].append(item.get('text',''))
  if item.get('type')=='image':
   try:
    b=base64.b64decode(item['data']);result['images'].append({'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'mime':item.get('mimeType')})
   except Exception as e:errors.append(repr(e))
 return result
for row in rows:
 phase=row.get('phase');rid=row.get('id')
 if phase=='send':
  v=rpc.setdefault(rid,{'sent':0,'completed':0,'types':[]});v['sent']+=1
  try:v['types'].append(json.loads(row['raw']).get('type'))
  except Exception:pass
 elif phase=='response' and rid:
  v=rpc.setdefault(rid,{'sent':0,'completed':0,'types':[]})
  if row.get('completed') is True:v['completed']+=1
 if phase not in ('line','stale-line') or not row.get('raw'):continue
 try:obj=json.loads(row['raw'])
 except Exception:continue
 typ=obj.get('type');events[str(typ)]+=1;tid=obj.get('toolCallId')
 if typ in ('tool_execution_start','tool_execution_update','tool_execution_end') and tid:
  t=tools.setdefault(tid,{'start':0,'updates':[],'ends':[],'name':obj.get('toolName')})
  if typ=='tool_execution_start':
   t['start']+=1;t['args']=obj.get('args')
  elif typ=='tool_execution_update':t['updates'].append(content(obj.get('partialResult')))
  else:t['ends'].append({'isError':obj.get('isError'),'result':content(obj.get('result'))})
generations=sorted({r.get('generation') for r in rows if r.get('generation') is not None})
last=rows[-1] if rows else {}
outcome={'trace_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'rows':len(rows),'generations':generations,'events':dict(events),'rpc':rpc,'tools':tools,'last_phase':last.get('phase'),'last_pending_ids':last.get('pendingIds'),'errors':errors}
(d/'engine-trace-summary.json').write_text(json.dumps(outcome,ensure_ascii=False,indent=2),encoding='utf8')
compact={'rows':len(rows),'generations':generations,'events':dict(events),'rpc':rpc,'tools':{k:{'start':v['start'],'updates':len(v['updates']),'ends':len(v['ends']),'last_update':v['updates'][-1] if v['updates'] else None,'end':v['ends'][-1] if v['ends'] else None} for k,v in tools.items()},'last_pending_ids':last.get('pendingIds'),'errors':errors}
print(json.dumps(compact,ensure_ascii=False))
