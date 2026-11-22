
import json
from pathlib import Path
D = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R2')
m = json.loads((D/'checks/ENTRY-GATE-MATRIX.json').read_text(encoding='utf-8'))
print('gates:')
for c in m['cases']:
    s = c.get('summary') or {}
    print('  %-22s exit=%-4s expected=%-4s match=%s cleanupVerified=%s alive=%s' % (
        c['id'], c['exit'], c['expected'], c['match'], s.get('cleanupVerified'), len(s.get('stillAliveAfterCleanup') or [])))
ht = [c for c in m['cases'] if c['id']=='gate-hard-timeout'][0]
s = ht['summary']
print('ht killAttempts:', json.dumps(s.get('killAttempts'), ensure_ascii=False))
print('ht protected:', json.dumps(s.get('protectedProcesses'), ensure_ascii=False))
print('ht ownedCount:', len(s.get('ownedProcesses') or []))
print('ht block:', json.dumps(m['hardTimeout'], ensure_ascii=False))
real = json.loads((D/'checks/REAL-CASE-RUNS.json').read_text(encoding='utf-8'))
print('real runs:', json.dumps(real['runs'], ensure_ascii=False))
print('file counts: on disk', len([p for p in D.rglob('*') if p.is_file()]))
