import datetime,hashlib,json,pathlib
source=pathlib.Path('C:/Users/12648/.codex/sessions/2026/11/06/rollout-2026-11-06T21-13-24-01a1b0fe-16d1-79d1-bd64-273d43e32a5c.jsonl')
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
events=[]
with source.open('rb') as f:
    for line in f:
        obj=json.loads(line)
        payload=obj.get('payload',{})
        if (payload.get('call_id')=='call_963625ed190d456698beebdc9a8809d9' and payload.get('type')=='custom_tool_call') or payload.get('completed_at_ms')==1793972584934:
            events.append(line)
assert len(events)==2
dest=out/'INCIDENT-ROLLOUT-RAW.jsonl';dest.write_bytes(b''.join(events))
print(json.dumps({'events':len(events),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
                  'startedUtc':datetime.datetime.fromtimestamp(1793972557.168,datetime.timezone.utc).isoformat(),
                  'completedUtc':datetime.datetime.fromtimestamp(1793972584.934,datetime.timezone.utc).isoformat()}))
