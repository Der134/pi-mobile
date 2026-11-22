import hashlib,json,pathlib
source=pathlib.Path('C:/Users/12648/.codex/sessions/2026/11/04/rollout-2026-11-04T15-38-39-01a1a57e-e5cc-7a00-ba25-f76f86b446fe.jsonl')
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
ids={'exec-5905957d-6f67-41b9-9a4b-f180fd7eeb2d','exec-685b22a5-edd6-4cdc-acef-03b4d167b548','exec-7478f6d3-d65b-4744-a2f9-cf8ae9e68fa5'}
lines=[]
with source.open('rb') as f:
    for line in f:
        if not any(i.encode() in line for i in ids):continue
        obj=json.loads(line);payload=obj.get('payload',{});item=payload.get('item',{})
        if obj.get('type')=='event_msg' and payload.get('type')=='item_completed' and item.get('id') in ids:lines.append(line)
assert len(lines)==3
dest=out/'INTERVENTION-ROLLOUT-RAW.jsonl';dest.write_bytes(b''.join(lines))
print(json.dumps({'items':len(lines),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
                  'times':[{'start':json.loads(l)['payload'].get('started_at_ms'),'end':json.loads(l)['payload'].get('completed_at_ms')} for l in lines]}))
