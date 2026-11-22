from pathlib import Path
import hashlib,json

out=Path(__file__).resolve().parent
root=out.parents[4]
work=Path(r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu/render')
work.mkdir()
log=root/'docs/pi-1.5-handoff/C3-R4/final-v2/phone-recovery-and-cases/server/requests.jsonl'
records=[json.loads(s) for s in log.read_text(encoding='utf8').splitlines()]
row=next(r for r in records if r.get('mode')=='large' and not r.get('followup'))
arguments=''
for frame in row['response'].split('\n\n'):
    if not frame.startswith('data: ') or frame=='data: [DONE]':continue
    obj=json.loads(frame[6:])
    for call in obj['choices'][0]['delta'].get('tool_calls',[]):
        if call.get('index')==0:arguments+=call.get('function',{}).get('arguments','')
args=json.loads(arguments)
assert args['label']=='A' and args['mode']=='large' and len(args['blob'])==512000
data=json.dumps(args,ensure_ascii=False).encode('utf8')
(work/'actual-arguments.json').write_bytes(data)
(out/'input.json').write_text(json.dumps({'source':str(log),'sourceSha256':hashlib.sha256(log.read_bytes()).hexdigest(),'serial':row['serial'],'responseBytes':len(row['response'].encode()),'argsBytes':len(data),'blobChars':len(args['blob']),'argsSha256':hashlib.sha256(data).hexdigest(),'temporaryInput':str(work/'actual-arguments.json')},indent=2),encoding='utf8')
print('prepared actual fixture arguments',len(data))
