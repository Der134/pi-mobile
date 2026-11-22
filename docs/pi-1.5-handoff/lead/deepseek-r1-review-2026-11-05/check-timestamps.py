from pathlib import Path
import hashlib,importlib.util,json,sys,types
sys.dont_write_bytecode=True
out=Path(__file__).resolve().parent;project=out.parents[3];work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
sample=project/'docs/pi-1.5-handoff/C3-R4/final-v2/phone-interrupt/session-0.jsonl';raw=sample.read_bytes()
records=[json.loads(line) for line in raw.decode('utf8').splitlines() if line.strip()]
users=[r for r in records if r.get('type')=='message' and r.get('message',{}).get('role')=='user']
message=users[-1]['message'];stamp=message['timestamp'];assert isinstance(stamp,int) and not isinstance(stamp,bool)
prompt='\n'.join(p.get('text','') for p in message['content'] if p.get('type')=='text')
def probe(file):
    spec=importlib.util.spec_from_file_location('isolated_session_probe',file);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    def transport(name,args,timeout):
        payload=b'files/pihome/sessions/probe/session.jsonl\n' if name=='session-list' else raw
        return types.SimpleNamespace(exit=0,stderr=b'',stdout=payload,text=lambda:payload.decode('utf8'))
    obj=mod.SessionProbe(transport,'com.pipocket.pipoc.debug')
    try:
        result=obj.bind_round(prompt,stamp,len(users)-1)
        outcome={'bound':True,'userCount':result['userCount'],'toolCount':len(result['toolCalls'])}
    except RuntimeError as error:outcome={'bound':False,'error':str(error)}
    outcome['parsedTimestamp']=obj.parse(raw)['users'][-1]['timestampMs']
    outcome['epochZero']=mod.SessionProbe._ts_ms(0)
    outcome['rejectBool']=mod.SessionProbe._ts_ms(True) is None
    outcome['isoParses']=isinstance(mod.SessionProbe._ts_ms('2026-11-05T00:00:00Z'),int)
    return outcome
old=project/'docs/pi-1.5-handoff/deepseek-workers/DS3-R1/tools/ds3r1/session_probe.py'
new=work/'ds3/tools/ds3r1/session_probe.py'
red=probe(old);green=probe(new)
assert not red['bound'] and green['bound'] and green['parsedTimestamp']==stamp and green['epochZero']==0 and green['rejectBool'] and green['isoParses']
result={'scope':'Real archived faux-provider session; fake read-only transport; zero device commands','sample':str(sample),'sampleSha256':hashlib.sha256(raw).hexdigest(),'actualTimestampType':type(stamp).__name__,'red':red,'green':green}
(out/'TIMESTAMP-RED-GREEN.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'oldBinds':red['bound'],'fixedBinds':green['bound'],'archivedTimestampType':type(stamp).__name__}))
