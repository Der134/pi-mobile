import hashlib, json, subprocess, time
from pathlib import Path
root=Path('F:/workspace/pi-mobile')
out=Path(__file__).resolve().parent
names=['AGENTS.md','PROJECT.md','MEMORY.md','TODO.md',
 'docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C4.md',
 'docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478/OPEN-ITEMS.json',
 'docs/pi-1.5-handoff/C1-R4/evidence/source-audit/model-field-guidance.json',
 'docs/pi-1.5-handoff/lead/C1-R4-review/REVIEW.md',
 'docs/pi-1.5-handoff/C1-R5/CONSUMER-HANDOFF.md',
 'docs/pi-1.5-handoff/C1-R5/consumers/FIELD-44.json',
 'docs/pi-1.5-handoff/C1-R5/consumers/FIELD-44.md',
 'docs/pi-1.5-handoff/C1-R5/consumers/sources/official/models.schema.json',
 'docs/pi-1.5-handoff/C4-R1/schema-audit/sources/official/packages/coding-agent/docs/models-configuration.md',
 'docs/pi-1.5-handoff/C4-R1/SHA256.json',
 'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip',
 'docs/pi-1.5-handoff/C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk']
rows=[]
for name in names:
    p=root/name;raw=p.read_bytes()
    rows.append({'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
assert rows[11]['sha256']=='c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75'
assert rows[12]['sha256']=='1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155'
repos=[]
for repo in [root,root/'pipocket']:
    head=subprocess.run(['git','rev-parse','HEAD'],cwd=repo,capture_output=True,check=True).stdout.decode().strip()
    status=subprocess.run(['git','status','--porcelain=v1'],cwd=repo,capture_output=True,check=True).stdout
    label='root' if repo==root else 'pipocket'
    (out/(label+'-status.stdout')).write_bytes(status)
    repos.append({'repository':str(repo),'head':head,'statusEvidence':label+'-status.stdout','statusSha256':hashlib.sha256(status).hexdigest()})
(out/'INPUTS-SHA256.json').write_text(json.dumps({'classification':'FACT','capturedAt':time.time(),'files':rows,'repositories':repos},indent=2),encoding='utf8')
print('BOUND',len(rows),'current inputs; both repository identities captured')
