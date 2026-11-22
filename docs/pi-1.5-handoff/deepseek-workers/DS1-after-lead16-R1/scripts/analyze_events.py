
import json, os
from pathlib import Path
base = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff')
files = {
 'prior_host_suite': base/'deepseek-workers/DS1-after-lead16/checks/raw/host.stdout.jsonl',
 'leader_final16_host': base/'lead/direct-closeout-2026-11-06/FINAL16/host.stdout.jsonl',
}
report={}
for label,p in files.items():
    raw = p.read_text(encoding='utf-8', errors='replace').splitlines()
    ev=[]; nondict=[]; parseerr=[]
    for i,line in enumerate(raw,1):
        s=line.strip()
        if not s: continue
        try: v=json.loads(s)
        except Exception: parseerr.append((i,s[:120])); continue
        if not isinstance(v,dict): nondict.append((i,str(v)[:120])); continue
        ev.append(v)
    suites={}
    for e in ev:
        if e.get('type')=='suite': suites[(e.get('suite') or {}).get('id')]=os.path.basename(str((e.get('suite') or {}).get('path','')).replace('\\','/'))
    tests={}
    order=[]
    for e in ev:
        if e.get('type')=='testStart':
            t=e.get('test') or {}
            tests[t.get('id')]={'id':t.get('id'),'name':t.get('name'),'file':suites.get(t.get('suiteID')),'start':e.get('time'),'done':None,'result':None,'hidden':None,'errors':[]}
            order.append(t.get('id'))
        elif e.get('type')=='testDone':
            tid=e.get('testID')
            if tid in tests:
                tests[tid]['done']=e.get('time'); tests[tid]['result']=e.get('result'); tests[tid]['hidden']=e.get('hidden')
        elif e.get('type')=='error':
            tid=e.get('testID')
            if tid in tests: tests[tid]['errors'].append({'error':e.get('error'),'stack':(e.get('stackTrace') or '')[:200]})
    times=[e['time'] for e in ev if isinstance(e.get('time'),(int,float))]
    t0=min(times); t1=max(times)
    report[label]={'path':str(p).replace('\\','/'),'lines':len(raw),'events':len(ev),'parseErr':parseerr,'nonDict':nondict,
        't0':t0,'t1':t1,'spanMs':round(t1-t0),'tests':[tests[i] for i in order],'suites':suites}
    print('=== %s ===' % label)
    print('lines=%d events=%d parseErr=%d nonDict=%d spanMs=%d' % (len(raw),len(ev),len(parseerr),len(nondict),round(t1-t0)))
    print('firstEvent=%s lastEvent=%s' % (json.dumps(ev[0])[:160], json.dumps(ev[-1])[:160]))
    if parseerr: print('parseErrSamples=', parseerr[:3])
    if nondict: print('nonDictSamples=', nondict[:5])
    print('visible cases:')
    for t in report[label]['tests']:
        if t['hidden']: continue
        if t['start'] is None: continue
        print('  id=%-3s relStart=%-8s dur=%-8s %-8s %-40s %s' % (
            t['id'], round(t['start']-t0), (None if t['done'] is None else round(t['done']-t['start'])),
            t['result'], (t['file'] or '')[:40], (t['name'] or '')[:70]))
    print('hidden/setup events count =', sum(1 for t in report[label]['tests'] if t['hidden']))
    print()
Path('D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537/checks/HOST-EVENTS-raw.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
print('WROTE checks/HOST-EVENTS-raw.json')
