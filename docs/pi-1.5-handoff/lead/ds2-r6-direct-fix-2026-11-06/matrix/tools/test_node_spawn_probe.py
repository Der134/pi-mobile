#!/usr/bin/env python3
"""Run the disposable probe on host Node only; no Android or ADB access."""
import hashlib,json,os,shutil,subprocess,uuid
from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix')
fixture=root/'fixtures/node-spawn-probe.cjs'
base=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
work=base/('lead-spawn-probe-host-'+uuid.uuid4().hex);work.mkdir()
nonce=uuid.uuid4().hex
node=shutil.which('node')
if not node:raise RuntimeError('host node not found')
try:
    cp=subprocess.run([node,str(fixture),str(work),nonce],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15)
    exit_code=cp.returncode
except subprocess.TimeoutExpired:
    exit_code='timeout'
    cp=None
source=work/('probe-node-spawn-'+nonce+'.jsonl')
raw=source.read_bytes() if source.exists() else b''
dest=root/'checks/SPAWN-PROBE-HOST.jsonl'
with dest.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
if dest.read_bytes()!=raw:raise IOError('archive differs')
events=[json.loads(line) for line in raw.splitlines()]
types=[x.get('type') for x in events]
before=[e for e in events if e.get('type')=='before_spawn']
after=[e for e in events if e.get('type')=='after_spawn']
exits=[e for e in events if e.get('type')=='child_exit']
checks={'host_exit_zero':exit_code==0,'one_before_one_after':len(before)==1 and len(after)==1,
        'before_precedes_after':bool(before and after) and before[0]['seq']<after[0]['seq'],
        'child_pid_and_exit':bool(after and exits) and isinstance(after[0]['childPid'],int) and exits[0]['code']==0 and exits[0]['childPid']==after[0]['childPid'],
        'heartbeat_before_spawn':bool(before) and any(e['type']=='heartbeat' and e['seq']<before[0]['seq'] for e in events),
        'heartbeat_after_spawn':bool(after) and any(e['type']=='heartbeat' and e['seq']>after[0]['seq'] for e in events),
        'end_observed':'probe_end' in types,
        'sequences_contiguous':[e['seq'] for e in events]==list(range(1,len(events)+1))}
report={'classification':'HOST ONLY; no ADB or Android','node':node,'exit':exit_code,
        'fixture_sha256':hashlib.sha256(fixture.read_bytes()).hexdigest(),
        'raw_sha256':hashlib.sha256(raw).hexdigest(),'checks':checks}
with (root/'checks/SPAWN-PROBE-HOST.json').open('x',encoding='utf8') as f:json.dump(report,f,indent=2);f.write('\n')
if work.resolve().parent!=base:raise RuntimeError('bad cleanup')
shutil.rmtree(work)
with (root/'checks/SPAWN-PROBE-HOST-CLEANUP.json').open('x',encoding='utf8') as f:json.dump({'root':str(work),'absent_after':not work.exists()},f,indent=2);f.write('\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if all(checks.values()) else 1)
