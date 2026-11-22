
import json, hashlib, os, re, glob, time
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
F16 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16')
chk = DELIV/'checks'; chk.mkdir(parents=True, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
def J(p): return json.loads(Path(p).read_text(encoding='utf-8'))

# ---------- 1. host events ----------
ev = J(ROOT/'checks'/'HOST-EVENTS-raw.json')
lead = ev['leader_final16_host']; prior = ev['prior_host_suite']
def rows(d):
    out=[]
    for t in d['tests']:
        if t['hidden'] or t['start'] is None: continue
        out.append({'testID':t['id'],'file':t['file'],'case':t['name'],'result':t['result'],
                    'startRelMs':round(t['start']-d['t0']),
                    'doneRelMs':None if t['done'] is None else round(t['done']-d['t0']),
                    'durationMs':None if t['done'] is None else round(t['done']-t['start']),
                    'errors':[{'error':(e['error'] or '')[:400]} for e in t['errors']]})
    return out
lead_rows = rows(lead); prior_rows = rows(prior)
lead_counts = {'success':0,'failure':0,'error':0}
for r in lead_rows: lead_counts[r['result']] = lead_counts.get(r['result'],0)+1
( chk/'HOST-EVENTS.json' ).write_text(json.dumps({
 'source_leader_full_suite': {'path': lead['path'], 'sha256': sha(lead['path']), 'events': lead['events'],
    'visibleCases': len(lead_rows), 'hiddenSetupCases': sum(1 for t in lead['tests'] if t['hidden']),
    'suiteSpanMs': lead['spanMs'], 'doneEvent': True, 'counts': lead_counts,
    'note': 'dart test --machine, --concurrency=1; startRelMs is relative to the run start event'},
 'source_prior_own_suite_log': {'path': prior['path'], 'sha256': sha(prior['path']), 'events': prior['events'],
    'visibleCases': len(prior_rows), 'suiteSpanMs': prior['spanMs'], 'doneEvent': False,
    'lastVisibleEvent': 'testStart testID 30 (auth async-stale) with no testDone',
    'finding': 'this delivered file is NOT the 34-case attempt-1 log; it is the aborted attempt-2 stream'},
 'leader_cases': lead_rows,
 'prior_own_cases': prior_rows,
}, ensure_ascii=False, indent=1), encoding='utf-8')

# ---------- 2. recompute 17/18 and 46/47 ----------
byid = {r['testID']: r for r in lead_rows}
def rel(a,b): return byid[b]['startRelMs']-byid[a]['startRelMs']
rec = {
 'frame': 'all numbers are RELATIVE TO THE RUN START EVENT (time=0) unless a field says caseRelative',
 'suite': {'visibleCases': len(lead_rows), 'counts': lead_counts, 'suiteSpanMs': lead['spanMs'],
           'processWallSeconds': J(F16/'host-COMMAND.json')['seconds'], 'exit': J(F16/'host-COMMAND.json')['exit']},
 'red4': {
  '17': {'case': byid[17]['case'], 'file': byid[17]['file'], 'startRelMs': byid[17]['startRelMs'],
         'doneRelMs': byid[17]['doneRelMs'], 'durationMs': byid[17]['durationMs'], 'result': byid[17]['result'],
         'error': byid[17]['errors'][0]['error'] if byid[17]['errors'] else None},
  '18': {'case': byid[18]['case'], 'file': byid[18]['file'], 'startRelMs': byid[18]['startRelMs'],
         'doneRelMs': byid[18]['doneRelMs'], 'durationMs': byid[18]['durationMs'], 'result': byid[18]['result'],
         'caseRelativeGapFrom17DoneMs': byid[18]['startRelMs']-byid[17]['doneRelMs'],
         'error': byid[18]['errors'][0]['error'] if byid[18]['errors'] else None},
  '46': {'case': byid[46]['case'], 'file': byid[46]['file'], 'startRelMs': byid[46]['startRelMs'],
         'doneRelMs': byid[46]['doneRelMs'], 'durationMs': byid[46]['durationMs'], 'result': byid[46]['result'],
         'error': byid[46]['errors'][0]['error'] if byid[46]['errors'] else None},
  '47': {'case': byid[47]['case'], 'file': byid[47]['file'], 'startRelMs': byid[47]['startRelMs'],
         'doneRelMs': byid[47]['doneRelMs'], 'durationMs': byid[47]['durationMs'], 'result': byid[47]['result'],
         'caseRelativeGapFrom46DoneMs': byid[47]['startRelMs']-byid[46]['doneRelMs'],
         'error': byid[47]['errors'][0]['error'] if byid[47]['errors'] else None},
 },
 'corrections': [
  {'claim': 'REPORT.md S2 table: 17 starts at +66,267 ms, timeout at +120,018 ms, 18 starts at +120,019 ms, 18 fails at +120,291 ms',
   'status': 'numbers correct but the frame is 17-start-relative for these four rows while the 46/47 rows of the SAME table are suite-relative',
   'verified': {'17_start_suite': byid[17]['startRelMs'], '17_timeout_case_rel': byid[17]['durationMs'],
                '18_start_case_rel': rel(17,18), '18_fail_case_rel': byid[18]['doneRelMs']-byid[17]['startRelMs']}},
  {'claim': 'REPORT.md S2 table: 46 at +324,515 ms, 46 timeout at +444,523 ms, 47 starts at +444,525 ms, 47 fails at +444,817 ms',
   'status': 'correct and suite-relative; the table mixes two time bases',
   'verified': {'46_start_suite': byid[46]['startRelMs'], '46_timeout_suite': byid[46]['doneRelMs'],
                '47_start_suite': byid[47]['startRelMs'], '47_done_suite': byid[47]['doneRelMs']}},
  {'claim': 'REPORT.md S2: wall clock 467.545 s',
   'status': 'mismatch with the source',
   'sourceValue': J(F16/'host-COMMAND.json')['seconds'], 'absolute': (F16/'host-COMMAND.json').as_posix()},
 ],
 'attempt1_parse_only': {
   'artifact': str((OLD/'checks/raw/host-PARSED.json')).replace('\\','/'),
   'sha256': sha(OLD/'checks/raw/host-PARSED.json'),
   'sourceFieldPointsTo': J(OLD/'checks/raw/host-PARSED.json')['source'],
   'visibleCases': J(OLD/'checks/raw/host-PARSED.json')['visibleCases'],
   'counts': J(OLD/'checks/raw/host-PARSED.json')['counts'],
   'case17': next(c for c in J(OLD/'checks/raw/host-PARSED.json')['cases'] if c['testID']==17),
   'case18': next(c for c in J(OLD/'checks/raw/host-PARSED.json')['cases'] if c['testID']==18),
   'finding': 'the parse says 34 cases and points at checks/raw/host.stdout.jsonl, but that file now holds 61 events / 17 cases ending at testStart 30, so the attempt-1 raw stream was overwritten by attempt 2; attempt-1 per-case numbers are derived-only',
 },
}
(chk/'RECOMPUTE-1718-4647.json').write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
print('HOST-EVENTS.json + RECOMPUTE-1718-4647.json written; lead counts =', lead_counts)
