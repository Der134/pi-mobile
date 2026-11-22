
import json
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R3-20261106-113548')
m = json.loads((ROOT/'checks/GATE-MATRIX-R3.json').read_text(encoding='utf-8'))
print('cases type:', type(m['cases']).__name__, 'len', len(m['cases']))
for c in m['cases']:
    if isinstance(c, str):
        print('  STRAY OUTPUT:', c)
        continue
    s = c.get('summary') or {}
    print('%-26s exit=%-4s exp=%-4s match=%-6s reason=%s' % (c['id'], c['exit'], c.get('expected'), c.get('match'), (s.get('reason') or '')[:90]))
    j = s.get('job') or {}
    print('    job:', json.dumps({k:j.get(k) for k in ('requested','created','assigned','handshake','terminated','activeAfterTerminate','activeAfterRun','leftoverTerminated','activeAfterLeftoverCleanup','error')}, ensure_ascii=False))
    print('    controlScope:', (s.get('gates') or {}).get('controlScope'), '| unproven:', len(s.get('unprovenDescendants') or []), '| cleanupVerified:', s.get('cleanupVerified'), '| rootExit:', s.get('exit'))
    print('    cases(events):', [(x.get('name','')[:30], x.get('result')) for x in (s.get('cases') or [])])
print()
print('leaf obs:', json.dumps(m.get('leafObservations'), ensure_ascii=False, indent=1)[:1200])
for name in ('checks/leaf/r3-shortparent-job.log','checks/leaf/r3-shortparent-treeonly.log'):
    p = ROOT/name
    print('--', name, 'exists=', p.exists())
    if p.exists():
        lines = p.read_text(encoding='utf-8', errors='replace').splitlines()
        print('   lines=', len(lines), 'first=', lines[0][:80] if lines else '', 'last=', lines[-1][:80] if lines else '')
