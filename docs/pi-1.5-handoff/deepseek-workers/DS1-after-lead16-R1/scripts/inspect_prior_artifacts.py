
import json
from pathlib import Path
D = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
def show(p, n=1400):
    try: t=(D/p).read_text(encoding='utf-8', errors='replace')
    except Exception as e: return 'READ_ERR %s %s' % (p,e)
    return t[:n] + ('\n...[truncated %d chars]' % max(0,len(t)-n))
print('#### ABORTED-RUN-attempt2.json ####'); print(show('checks/ABORTED-RUN-attempt2.json', 1200))
print()
# host-PARSED structure
p = D/'checks/raw/host-PARSED.json'
v = json.loads(p.read_text(encoding='utf-8'))
print('#### host-PARSED.json #### type=%s' % type(v).__name__)
if isinstance(v, dict):
    print('keys=', list(v.keys())[:20])
    for k in v:
        val=v[k]
        print('  %s -> %s' % (k, (str(val)[:200])))
    # find list of cases
    for k in v:
        if isinstance(v[k], list) and v[k] and isinstance(v[k][0], dict):
            print('  list %s len=%d sample=%s' % (k, len(v[k]), json.dumps(v[k][0], ensure_ascii=False)[:300]))
elif isinstance(v, list):
    print('len=', len(v)); print('sample=', json.dumps(v[0], ensure_ascii=False)[:300])
print()
print('#### BUDGET-ANALYSIS.json ####'); print(show('checks/BUDGET-ANALYSIS.json', 5000))
