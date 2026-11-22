import hashlib,json,pathlib
source=pathlib.Path('C:/Users/12648/.codex/sessions/2026/11/04/rollout-2026-11-04T15-38-39-01a1a57e-e5cc-7a00-ba25-f76f86b446fe.jsonl')
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
ids={'exec-523672f7-7202-4981-9afa-c41b43f2aeca','exec-e1e4f29f-ea18-4dc7-8e2e-7ad411f8047c','exec-ce4e26ea-9fd0-427f-aee1-8f1084ba8b03'}
lines=[]
with source.open('rb') as f:
    for line in f:
        if not any(i.encode() in line for i in ids):continue
        obj=json.loads(line);payload=obj.get('payload',{});item=payload.get('item',{})
        if obj.get('type')=='event_msg' and payload.get('type')=='item_completed' and item.get('id') in ids:lines.append(line)
assert len(lines)==3
dest=out/'DEVICE-ROLLOUT-RAW.jsonl';dest.write_bytes(b''.join(lines))
print(json.dumps({'items':len(lines),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
                  'times':[{'start':json.loads(l)['payload'].get('started_at_ms'),'end':json.loads(l)['payload'].get('completed_at_ms')} for l in lines]}))
