from pathlib import Path
import copy, importlib.util, json, os, sys, tempfile
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
candidate=work/'candidate'; project=out.parents[4]
os.environ['TEMP']=os.environ['TMP']=str(work/'test-temp');tempfile.tempdir=str(work/'test-temp')
sys.dont_write_bytecode=True
sys.path.insert(0,str(candidate/'tests/support'));sys.path.insert(0,str(candidate/'ds6'))
import app_e2e as E
import ds6_app_runner as fixed
import ds6_common as common
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6'
old=load('original_app_verifier',source/'ds6_app_runner.py')
old.events_mod=load('original_event_verifier',source/'ds6_events.py')
sim=E.Sim('fresh-verifier-direct')
result={'scope':'Actual fresh lifecycle on fake adb plus original/patched offline verifier with identical evidence; no real device commands'}
try:
    for label,stage in [('A','defer'),('B','observe'),('C','verify')]:
        prep=sim.run_stage('prepare',extra=['--series-fresh','--fresh-label',label,'--fresh-stage',stage]);assert prep['verdict']=='PASS',prep
        sim.run_harness('fresh-faux.ts',sim.bundle()['workspace'],stage=stage)
        cap=sim.run_stage('capture',extra=['--fresh-label',label]);assert cap['verdict']=='AWAITING_VISUAL_CONFIRM',cap
        stage_dir=Path(sim.out)/label;request=sim.read_json(str(stage_dir/'visual-confirm-request.json'))
        args=['--fresh-label',label,'--visual-note','SIMULATED test approval only; no actual device visual evidence']
        for shot in request['screenshots']:args+=['--seen-sha',shot['sha256']]
        assert sim.run_stage('confirm-visual',extra=args)['verdict']=='PASS'
        assert sim.run_stage('capture',extra=['--fresh-label',label])['verdict']=='PASS'
    exp=common.load_expect(sim.expect_path);series=sim.series()
    result['positiveMain']=sim.run_stage('verify-fresh')['verdict'];assert result['positiveMain']=='PASS'
    capture_path=Path(sim.out)/'C/app-capture.json';confirm_path=Path(sim.out)/'C/visual-confirm.json'
    baseline=json.loads(capture_path.read_text(encoding='utf8'));confirm=confirm_path.read_bytes()
    for name,mutate in [('missingScreenshots',lambda c:c.update(screenshots=[])),('wrongEngineUid',lambda c:c['engineProcess'].update(uid='99999')),('missingVisualSidecar',lambda c:None)]:
        capture=copy.deepcopy(baseline);mutate(capture);capture_path.write_text(json.dumps(capture),encoding='utf8')
        if name=='missingVisualSidecar':confirm_path.unlink()
        outcomes={}
        for key,module in [('red',old),('green',fixed)]:
            try:outcomes[key]=module.verify_fresh(exp,series,sim.out)['verdict']
            except (common.InputRejected,common.Blocked) as error:outcomes[key]='REJECTED: '+str(error)
        result[name]=outcomes
        assert outcomes['red']=='PASS' and outcomes['green']!='PASS',outcomes
        capture_path.write_text(json.dumps(baseline),encoding='utf8');confirm_path.write_bytes(confirm)
    (out/'FRESH-VERIFIER-RED-GREEN.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(result,ensure_ascii=False))
finally:sim.close()
