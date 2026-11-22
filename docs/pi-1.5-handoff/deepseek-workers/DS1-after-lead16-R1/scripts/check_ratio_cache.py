
import json, re
from pathlib import Path
D = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
F16 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16')

parsed = json.loads((D/'checks/raw/host-PARSED.json').read_text(encoding='utf-8'))
print('== host-PARSED.json ==')
print('source=', parsed['source'])
print('events=%s visibleCases=%s counts=%s lastEventRelMs=%s unparsable=%s' % (parsed['events'], parsed['visibleCases'], parsed['counts'], parsed['lastEventRelMs'], parsed['unparsableLines']))
print('cases (17,18,23,24,35,46,47):')
for c in parsed['cases']:
    if c['testID'] in (17,18,23,24,35,46,47):
        print('  ', json.dumps({k:c.get(k) for k in ('testID','file','case','result','startRelMs','endRelMs','durationMs')}, ensure_ascii=False))
print('first/last case:', json.dumps(parsed['cases'][0], ensure_ascii=False), json.dumps(parsed['cases'][-1], ensure_ascii=False))
print()

print('== ratio check ==')
decode = 129 + 404
total = 90087
print('decodeOnlyMs 129+404 = %d ; totalMs = %d ; ratio = %.6f%% ; "<0.5%%" claim holds? %s' % (decode, total, decode/total*100, decode/total*100 < 0.5))
print('decode as share of total (permille) = %.4f' % (decode/total*1000))
print()

print('== ANALYSIS-S3-probe-budget.json (top keys) ==')
s3 = json.loads((D/'checks/raw/ANALYSIS-S3-probe-budget.json').read_text(encoding='utf-8'))
def walk(o, path='', depth=0):
    if depth>2: return
    if isinstance(o, dict):
        for k,v in o.items(): walk(v, path+'/'+k, depth+1)
    elif isinstance(o, list):
        print('  list %s len=%d' % (path, len(o)))
        if o: walk(o[0], path+'[0]', depth+1)
    else:
        s=str(o)
        print('  %-52s = %s' % (path, s[:120]))
walk(s3)
print()
print('== cache keyword scan in prior delivery (md/json, excluding raw) ==')
pat = re.compile(r'(cache|缓存|冷|热)')
hits=0
for p in sorted(D.rglob('*')):
    if not p.is_file(): continue
    if '\\checks\\raw\\' in str(p): continue
    if p.suffix.lower() not in ('.md','.json','.txt','.ps1','.py','.dart','.cjs','.mjs'): continue
    try: txt = p.read_text(encoding='utf-8', errors='replace')
    except Exception: continue
    for i,line in enumerate(txt.splitlines(),1):
        if pat.search(line):
            hits+=1
            if hits<=40: print('  %s:%d: %s' % (p.name, i, line.strip()[:150]))
print('  total keyword lines =', hits)
print()
print('== FINAL16 host COMMAND / REPORT claims ==')
for name in ('host-COMMAND.json','REPORT.md'):
    p=F16/name
    if not p.exists(): print(' missing', name); continue
    print(' ', name, 'exists', p.stat().st_size)
cmds=list(F16.glob('*COMMAND*.json'))+list(F16.glob('*.json'))
print(' FINAL16 json files:', [x.name for x in F16.glob('*.json')][:20])
