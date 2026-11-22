
import json
from pathlib import Path
DELIV = Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R1'); OLD = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16')
p = DELIV/'checks/SUITE-STATUS.json'
s = json.loads(p.read_text(encoding='utf-8'))
s['prior_worker_attempts']['per_file_new_process'] = {
 'raw': 'checks/raw/perfile-leader_settings_closeout_test.stdout.jsonl',
 'sha256': 'recorded in the prior delivery SHA256.json',
 'cases': [
   {'id':3,'name':'reset quarantine is existing runtime, never first installation','result':'success','durationMs':16722},
   {'id':4,'name':'legacy factory migration joins the actual pi settings lock','result':'success','durationMs':23228},
   {'id':5,'name':'initial settings and preservation use the same actual helper','result':'success','durationMs':26161},
   {'id':6,'name':'first save prepares bundled runtime then takes the common lock','result':'error','durationMs':120015},
   {'id':7,'name':'first save fails closed if bundled runtime cannot be prepared','result':'failure','durationMs':384}],
 'doneEvent': {'success': False, 'time': 188424},
 'reading': 'even with one file per process, the install case hits its own 120 s gate and the next case fails 384 ms later: the pollution is intra-file (same isolate), not cross-file',
}
s['prior_worker_attempts']['victim_alone_new_process'] = {
 'raw': 'checks/raw/perfile-ds1_r2_exception_host__fresh-case-fresh-bad-manifest-keeps-the-common-settings-lock.stdout.jsonl',
 'case': 'fresh case fresh-bad-manifest keeps the common settings lock contract', 'result': 'success', 'durationMs': 211,
 'reading': 'the 18/47 class of victim passes when it is the only case in the process; combined with this round\'s own real-victim run (161 ms / 146 ms) the "victim is an independent lock defect" hypothesis is rejected',
}
p.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding='utf-8')
print('SUITE-STATUS.json updated')
