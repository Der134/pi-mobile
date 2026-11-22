
import json, hashlib, glob, os
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537'); DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1')
OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
chk = DELIV/'checks'; chk.mkdir(parents=True, exist_ok=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()
def parse_machine(path):
    ev=[]
    for line in Path(path).read_text(encoding='utf-8', errors='replace').splitlines():
        line=line.strip()
        if not line: continue
        try:
            v=json.loads(line)
        except Exception: continue
        if isinstance(v,dict): ev.append(v)
    tests={}; order=[]
    for e in ev:
        if e.get('type')=='testStart' and isinstance(e.get('test'),dict):
            t=e['test']; tests[t.get('id')]={'id':t.get('id'),'name':t.get('name'),'start':e.get('time'),'done':None,'result':None,'hidden':None}
            order.append(t.get('id'))
    for e in ev:
        if e.get('type')=='testDone' and e.get('testID') in tests:
            tests[e['testID']].update(done=e.get('time'), result=e.get('result'), hidden=e.get('hidden'))
    errs={}
    for e in ev:
        if e.get('type')=='error': errs.setdefault(e.get('testID'),[]).append((e.get('error') or '')[:500])
    rows=[]
    for i in order:
        t=tests[i]
        rows.append({'id':t['id'],'name':t['name'],'hidden':t['hidden'],'result':t['result'],
                     'startMs':t['start'],'doneMs':t['done'],'durationMs':None if None in (t['start'],t['done']) else round(t['done']-t['start']),
                     'errors':errs.get(i,[])})
    done=[e for e in ev if e.get('type')=='done']
    return {'path':str(path).replace('\\','/'),'sha256':sha(path),'events':len(ev),'cases':rows,
            'machineSuccess': (done[0].get('success') if done else None), 'spanMs': (done[0].get('time') if done else None)}

runs = {
 'probe_same_process_budget_1500_install_6000': parse_machine(ROOT/'checks/ops/iso-probe-same-process.stdout.txt'),
 'probe_control_budget_15000_install_6000': parse_machine(ROOT/'checks/ops/iso-control-budget-covers.stdout.txt'),
 'probe_fresh_process_on_polluted_dir': parse_machine(ROOT/'checks/ops/iso-fresh-process.stdout.txt'),
 'real_entry_pair_budget_2s': parse_machine(ROOT/'checks/ops/real-pair-2s.stdout.txt'),
 'real_victim_alone_plain_flutter': parse_machine(ROOT/'checks/ops/real-victim-alone.stdout.txt'),
}
for pat,key in ((ROOT/'checks/iso-results/r1demo-*.machine.jsonl','entry_demo_victim_alone'),
                (ROOT/'checks/iso-results/r1after-*.machine.jsonl','accidental_plain_name_split_run')):
    fs=sorted(glob.glob(str(pat)))
    if fs: runs[key]=parse_machine(fs[-1])
def evidence(p):
    p=Path(p)
    return {'path':str(p).replace('\\','/'),'exists':p.exists(),'sha256':sha(p) if p.exists() else None,
            'content': json.loads(p.read_text(encoding='utf-8')) if p.exists() else None}
iso = {
 'scope': 'Windows host only; framework-timing evidence with controlled seams; NOT real asset timing, NOT device, NOT a performance pass',
 'why_this_matters': 'the leader full-suite log shows a timed-out case followed 1-2 ms later by the next case in the same process; this round tests whether package:test cancels the pending work (it does not) and whether a per-case process removes the pollution',
 'design': {
   'runner': 'F:/flutter-sdk/bin/flutter.bat test --no-pub --machine --concurrency=1 (same runner as the real host suite)',
   'seam': 'probe installer duration and the case budget come from env (DS1_ISO_INSTALL_MS / DS1_ISO_BUDGET_MS); real-entry pair uses DS1_ISO_BUDGET_SEC to shorten only the first case budget',
   'red_kept': 'the timed-out case is left failing on purpose; no assertion was deleted or loosened',
 },
 'runs': runs,
 'evidence_files': {
   'timed_out_case': evidence(ROOT/'iso/a/timed-out-case.json'),
   'next_case_same_process': evidence(ROOT/'iso/a/next-case.json'),
   'fresh_process_on_same_dir': evidence(ROOT/'iso/a/fresh-process.json'),
   'control_next_case_budget_covers_work': evidence(ROOT/'iso/b/next-case.json'),
   'state_after_process_exit': evidence(ROOT/'checks/ISOLATION-STATE.json'),
   'real_pair_state_after_exit': evidence(ROOT/'checks/REAL-PAIR-STATE.json'),
 },
 'findings': {
   'framework_does_not_cancel': 'FACT: probe case 3 hits TimeoutException at 1.5 s and case 4 starts 1 ms later while the installer Future is still running (writesDuringInstall=2 of 6 at that point).',
   'next_case_reads_same_state': 'FACT: the next case in the same process observed inProcessGuardHeld=true, staging dir with 2 chunks and the lock file held-by-a.',
   'pollution_caused_by_timeout': 'FACT (control): with the budget larger than the work (15 s vs 6 s) the very same detector case fails on "guard held = false", i.e. no pollution appears - the detector is meaningful and the pollution is caused by the timeout, not by the probe design.',
   'fresh_process_is_clean': 'FACT: a new process on the same polluted directory starts with inProcessGuardHeld=false while the on-disk residual (staging/lock) is still visible, so the 18/47 failure mode cannot repeat there.',
   'process_exit_stops_the_work': 'FACT: the polluting run left 2 of 6 chunks, settings untouched; the directory hash/mtime set was identical immediately after exit and 8 s later, and no flutter_tester/dart child survived (0 matches).',
   'real_entry_reproduces_the_real_victim': 'FACT: with the real product path and the real asset16 archives, a 2 s budget on "first save prepares bundled runtime then takes the common lock" produced TimeoutException at 2,014 ms; the next case started 1 ms later and failed with RpcException "Bad state: 引擎资产安装正在进行" thrown at package:pipocket/engine_service.dart 1574:7 - the same text the leader log shows for case 47, now in 5 s instead of 464 s.',
   'same_real_victim_passes_alone': 'FACT: the real victim case alone in a fresh process passes (161 ms and 146 ms in two runs, exit 0, no leaked process), so the failure is not an independent lock defect.',
   'real_pair_residual': 'FACT: after the killed real pair run the support tree held 606 staging entries under .engine-assets-staging-<id>/pi-apk, no active marker and no lock, and nothing changed in the following 8 s.',
 },
 'limits': [
   'the probe installer is a stand-in for EngineAssetTransaction; only the real-entry pair uses the real product code and archives',
   'the shortened budgets are experiment seams: 240 s vs 120 s remains a candidate host test budget and is not a device or product performance statement',
   'no cold/warm cache state was measured in any of these runs',
 ],
}
(chk/'TIMEOUT-ISOLATION.json').write_text(json.dumps(iso, ensure_ascii=False, indent=1), encoding='utf-8')
for k,v in runs.items():
    print('%-42s cases=%d success=%s' % (k, len([c for c in v['cases'] if not c['hidden']]), v['machineSuccess']))
    for c in v['cases']:
        if c['hidden']: continue
        print('    id=%-2s %-9s dur=%-7s %s' % (c['id'], c['result'], c['durationMs'], (c['name'] or '')[:78]))

# ---------------- SUITE STATUS ----------------
perfile = parse_machine(OLD/'checks/raw/perfile-leader_settings_closeout_test.stdout.jsonl')
hostev = json.loads((DELIV/'checks/HOST-EVENTS.json').read_text(encoding='utf-8'))
rec  = json.loads((DELIV/'checks/RECOMPUTE-1718-4647.json').read_text(encoding='utf-8'))
F16CMD = json.loads((Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/host-COMMAND.json')).read_text(encoding='utf-8'))
suite = {
 'this_round_reran_full_suite': False,
 'basis': 'the dispatch allows evidence correction without re-unpacking the slow suite; a new full run would cost ~7.8 min of real unpacking and is not needed for the corrections below. What WAS run this round is listed under runs_this_round.',
 'leader_original_full_suite': {
   'log': hostev['source_leader_full_suite']['path'], 'sha256': hostev['source_leader_full_suite']['sha256'],
   'visibleCases': hostev['source_leader_full_suite']['visibleCases'],
   'counts': hostev['source_leader_full_suite']['counts'],
   'suiteSpanMs': hostev['source_leader_full_suite']['suiteSpanMs'],
   'processWallSeconds': F16CMD['seconds'], 'exit': F16CMD['exit'],
   'redCases': ['testID 17 (error, 120018 ms)', 'testID 18 (failure, 272 ms)', 'testID 46 (error, 120008 ms)', 'testID 47 (failure, 292 ms)'],
 },
 'prior_worker_attempts': {
   'attempt1_one_process_9_files': {'raw': 'checks/raw/host.stdout.jsonl (overwritten by attempt 2)', 'derived': 'checks/raw/host-PARSED.json visibleCases=34 counts={"success":29,"error":3,"failure":2} lastEventRelMs=424082', 'wallSecondsFromCommand': 426.036, 'status': 'derived-only; the raw stream is gone'},
   'attempt2_one_process_9_files': {'raw': 'checks/raw/host.stdout.jsonl (61 parseable events, 17 visible cases, last event = testStart testID 30)', 'status': 'aborted after the machine stream stopped advancing; evidence checks/ABORTED-RUN-attempt2.json'},
   'per_file_new_process': {'raw': perfile['path'], 'sha256': perfile['sha256'],
     'cases': [{'id':c['id'],'name':c['name'],'result':c['result'],'durationMs':c['durationMs']} for c in perfile['cases'] if not c['hidden']],
     'reading': 'even one file per process, case 46 still hits its own gate and 47 fails right after it: the pollution is intra-file, not cross-file'},
 },
 'runs_this_round': {
   'real_victim_alone_plain_flutter': {'result':'success','durationMs':161,'note':'new process, original 120 s gate untouched'},
   'real_victim_alone_via_entry': {'result':'success','durationMs':146,'exit':0,'leakedProcesses':0},
   'real_entry_pair_short_budget_2s': {'case1':{'result':'error','durationMs':2014},'case2':{'result':'failure','error':'RpcException: 引擎资产状态安装正在进行'},'processSeconds':5.05},
   'accidental_run_disclosed': {'what':'a broken --plain-name quoting made flutter run the whole closeout file once', 'observed': 'the real first-save case passed at 78,203 ms under its original 120 s gate in that process', 'raw':'checks/iso-results/r1after-*.machine.jsonl', 'status':'NOT a pass claim: accidental invocation, cache state unmeasured, single observation'},
 },
 'unknowns': ['cold/warm cache state for every run above', 'whether the 240 s candidate budget is enough for a full 9-file suite on this host', 'Android/device first-save timing (DS6)'],
}
(chk/'SUITE-STATUS.json').write_text(json.dumps(suite, ensure_ascii=False, indent=1), encoding='utf-8')
print('perfile 46/47:', [(c['id'],c['result'],c['durationMs']) for c in perfile['cases'] if not c['hidden'] and c['id'] in (46,47)])
print('SUITE-STATUS written')
