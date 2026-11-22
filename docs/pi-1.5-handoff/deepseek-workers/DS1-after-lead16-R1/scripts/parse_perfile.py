
import json
from pathlib import Path
OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
def parse(path):
    ev=[json.loads(l) for l in Path(path).read_text(encoding='utf-8',errors='replace').splitlines() if l.strip().startswith('{')]
    tests={}; order=[]
    for e in ev:
        if e.get('type')=='testStart' and isinstance(e.get('test'),dict):
            t=e['test']; tests[t['id']]={'id':t['id'],'name':t['name'],'start':e.get('time'),'done':None,'result':None,'hidden':None}; order.append(t['id'])
    for e in ev:
        if e.get('type')=='testDone' and e.get('testID') in tests: tests[e['testID']].update(done=e.get('time'),result=e.get('result'),hidden=e.get('hidden'))
    errs={}
    for e in ev:
        if e.get('type')=='error': errs.setdefault(e.get('testID'),[]).append((e.get('error') or '')[:300])
    out=[]
    for i in order:
        t=tests[i]
        if t['hidden']: continue
        out.append({'id':t['id'],'name':t['name'],'result':t['result'],'durationMs':None if None in (t['start'],t['done']) else round(t['done']-t['start']),'error':(errs.get(i) or [None])[0]})
    done=[e for e in ev if e.get('type')=='done']
    return out, (done[0] if done else None)
cases, done = parse(OLD/'checks/raw/perfile-leader_settings_closeout_test.stdout.jsonl')
for c in cases: print('id=%-3s %-9s dur=%-7s %s' % (c['id'], c['result'], c['durationMs'], (c['name'] or '')[:70]))
print('done event:', done)
print()
cases2, done2 = parse(OLD/'checks/raw/perfile-ds1_r2_exception_host__fresh-case-fresh-bad-manifest-keeps-the-common-settings-lock.stdout.jsonl')
for c in cases2: print('two: id=%-3s %-9s dur=%-7s %s' % (c['id'], c['result'], c['durationMs'], (c['name'] or '')[:70]))
print('done:', done2)
