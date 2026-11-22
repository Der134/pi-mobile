import importlib.util,json,pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('audit_cli_suite',root/'tests/run_cli_suite_r2.py')
suite=importlib.util.module_from_spec(spec)
spec.loader.exec_module(suite)
baseline=suite.driver_phase_crash()
state_file=root/'checks/cli/neg-phase-crash-resume/gate/run-state.json'
baseline_state=json.loads(state_file.read_text(encoding='utf-8'))
original=suite.run_cli
def reject_before_resume(case,tag,cfg_path,world_path,**kw):
    return original(case,tag+'-FOREIGN-RUN',cfg_path,world_path,**kw)
suite.run_cli=reject_before_resume
wrong_tag=suite.driver_phase_crash()
wrong_state=json.loads(state_file.read_text(encoding='utf-8'))
report={'scope':'SIMULATED real Python CLI invocation; own files only; unchanged source/test under review','baseline':baseline,'baselineProgress':{'phaseIndex':baseline_state.get('phaseIndex'),'pausedPhaseIndex':baseline_state.get('pausedPhaseIndex'),'phases':baseline_state.get('phases'),'pendingTag':(baseline_state.get('pendingVisual')or{}).get('tag')},'wrongTag':wrong_tag,'wrongTagProgress':{'phaseIndex':wrong_state.get('phaseIndex'),'phases':wrong_state.get('phases'),'pendingVisual':wrong_state.get('pendingVisual')},'falsePositive':all(c['pass'] for c in wrong_tag['checks']) and wrong_tag['resumed']['status']=='BLOCKED'}
(root/'audit-cli-driver-gap.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps({'baselineDriverExit':baseline['driverExit'],'baselineResumeStatus':baseline['resumed']['status'],'baselineResumeExit':baseline['resumed']['exit'],'baselineProgress':report['baselineProgress'],'wrongTagResumeStatus':wrong_tag['resumed']['status'],'wrongTagResumeExit':wrong_tag['resumed']['exit'],'wrongTagChecks':wrong_tag['checks'],'wrongTagProgress':report['wrongTagProgress'],'falsePositive':report['falsePositive']},ensure_ascii=False))
cmd=[sys.executable,'-X','utf8','-B',str(root/'audit-repro-driver.py')]
r=subprocess.run(cmd,cwd=root,capture_output=True,text=True,encoding='utf-8',timeout=120)
(root/'audit-repro.stdout.log').write_text(r.stdout,encoding='utf-8')
(root/'audit-repro.stderr.log').write_text(r.stderr,encoding='utf-8')
(root/'audit-repro-run.json').write_text(json.dumps({'argv':cmd,'cwd':str(root),'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr},indent=2),encoding='utf-8')
print(r.stdout,end='')
sys.exit(r.returncode)
