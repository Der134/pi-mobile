from pathlib import Path
import json,hashlib
p=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/lens-v6-raw/1793975403174758500-ed4cec2af17a430c9a5e30aa9886141e.jsonl')
b=p.read_bytes();rows=[json.loads(x) for x in b.splitlines() if x.strip()];tools=[r['data'] for r in rows if r['type']=='tool_result']
result={'rawSha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(rows),'uniqueTools':sorted({x['toolName'] for x in tools}),'toolCalls':len(tools),'errors':[(x['callId'],x['toolName'],str(x['contentText'])[:240]) for x in tools if x['isError']],'finalKinds':[r['type'] for r in rows if r['type'] in ('restored','fixture_final','blocked','error')], 'phaseEnd':[r['data']['phase'] for r in rows if r['type']=='phase_end'],'identityCount':{'runId':len({r['run_id'] for r in rows}),'nonce':len({r['nonce'] for r in rows}),'series':len({r['series_id'] for r in rows})}, 'continuousSeq':[r['seq'] for r in rows]==list(range(1,len(rows)+1))}
print(json.dumps(result,indent=2,ensure_ascii=True))
