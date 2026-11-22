
import json
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R2-20261106-104754')
m = json.loads((ROOT/'checks'/'ENTRY-GATE-MATRIX.json').read_text(encoding='utf-8'))
for c in m['cases']:
    s = c.get('summary') or {}
    print('==', c['id'], 'exit=', c['exit'], 'expected=', c['expected'], 'match=', c['match'])
    print('   reason:', s.get('reason'))
    print('   gates:', json.dumps(s.get('gates'), ensure_ascii=False))
    print('   hardTimeoutHit:', s.get('hardTimeoutHit'), 'cleanupVerified:', s.get('cleanupVerified'),
          'cleanupGraceSec:', s.get('cleanupGraceSec'), 'cleanupWaitSeconds:', s.get('cleanupWaitSeconds'))
    print('   rootProcess:', json.dumps(s.get('rootProcess'), ensure_ascii=False))
    op = s.get('ownedProcesses') or []
    print('   ownedProcesses(%d):' % len(op), [(o.get('pid'), o.get('name'), o.get('parent')) for o in op][:8])
    ka = s.get('killAttempts') or []
    print('   killAttempts(%d):' % len(ka), [(k.get('pid'), k.get('action'), k.get('taskkillExit'), (k.get('stderr') or '')[:40]) for k in ka][:8])
    print('   stillAliveAfterCleanup:', s.get('stillAliveAfterCleanup'))
    print('   cases:', [(x.get('name','')[:40], x.get('result'), x.get('doneMs')) for x in (s.get('cases') or [])])
    print()
print('hardTimeout block:', json.dumps(m['hardTimeout'], ensure_ascii=False)[:800])
