
import json
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754')
m = json.loads((ROOT/'checks'/'ENTRY-GATE-MATRIX.json').read_text(encoding='utf-8'))
for c in m['cases']:
    if c['id'] != 'gate-external-kill': continue
    print('exit=', c['exit'], 'match=', c['match'])
    print('runInfo=', json.dumps(c.get('runInfo'), ensure_ascii=False))
    print('externalKillAttempts=', json.dumps(c.get('externalKillAttempts'), ensure_ascii=False))
    s = c.get('summary') or {}
    print('summary.reason=', s.get('reason'))
    print('owned=', [(o.get('pid'),o.get('name'),o.get('parent')) for o in (s.get('ownedProcesses') or [])])
    print('cases=', [(x.get('name','')[:50], x.get('result'), x.get('startMs'), x.get('doneMs')) for x in (s.get('cases') or [])])
    print('machineLog=', s.get('machineLog'))
    ml = Path(s.get('machineLog'))
    if ml.exists():
        txt = ml.read_text(encoding='utf-8', errors='replace').strip().splitlines()
        print('machine lines=', len(txt))
        for line in txt[-4:]: print('  ', line[:200])
