"""No-device rejection witnesses for DS2-R1. All remote transport is in memory.

The optional local Node probe imports the real fixture with a clearly synthetic pi-ai
API shim; it only tests initialization, not tool/provider capability.
"""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,os,shutil,subprocess,sys,tempfile
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent
SOURCE=Path(r'F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R1')
WORK=Path(tempfile.mkdtemp(prefix='pipocket-ds2r1-script-review-'))
shutil.copytree(SOURCE/'ds6',WORK/'ds6')
sys.path.insert(0,str(WORK/'ds6'))
import ds6_common as common
import ds6_events as events_mod
import ds6_app_runner as app
spec=ast.parse((SOURCE/'tests/test_no_device_negatives.py').read_text(encoding='utf8'))
keep=[]
for node in spec.body:
    if isinstance(node,ast.FunctionDef) and node.name in ['ev','build_matrix_events']:
        keep.append(node)
    elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ['INITIAL','CHANGED'] for t in node.targets):
        keep.append(node)
defs={'hashlib':hashlib,'events_mod':events_mod}
exec(compile(ast.Module(body=keep,type_ignores=[]),'original-fixture-builders','exec'),defs)
initial=common.sha256_file(WORK/'ds6/fixture/sample.initial.ts');defs['INITIAL']=initial
run_id='audit-20261105-001';nonce='audit-nonce'
ev=defs['build_matrix_events'](run_id)
for item in ev:item['nonce']=nonce
assert events_mod.verify_matrix(ev,initial)['verdict']=='PASS'
results={'scope':'NO_DEVICE_ACTIONS; only fake recorded transport. Positive event vectors are original DS2 test builders, explicitly synthetic, not product evidence','workRoot':str(WORK),'sources':{n:hashlib.sha256((SOURCE/'ds6'/n).read_bytes()).hexdigest() for n in ['ds6_app_runner.py','ds6_common.py','ds6_events.py','fixture/fresh-faux.ts','fixture/matrix-faux.ts']}}
case=WORK/'verify';case.mkdir()
bundle={'runId':run_id,'nonce':nonce,'workspace':app.user_workspace(run_id)}
capture={'runId':run_id,'nonce':nonce,'events':'\n'.join(json.dumps(e) for e in ev),'engineProcess':{'pid':4242,'cmdline':'node pi-apk/dist/bundle/cli.js --mode rpc','parentCmdline':'/system/bin/sh NOT_THE_APP'},'dumps':[{'xml':'<hierarchy><node text="'+' '.join(app.TOOL_NAMES)+'"/></hierarchy>'}],'screenshots':['NONEXISTENT.png']}
(case/'app-bundle.json').write_text(json.dumps(bundle),encoding='utf8');(case/'app-capture.json').write_text(json.dumps(capture),encoding='utf8')
verdict=app.verify({'packageName':'com.pipocket.pipoc.debug'},str(case))
assert verdict['verdict']=='PASS' and verdict['checks']['engineIsChildOfAppProcess'] is False
results['wrong_parent_and_no_real_cards_or_screenshot_pass']={'verdict':verdict['verdict'],'checks':verdict['checks'],'actualScreenshotExists':(case/'NONEXISTENT.png').exists(),'uiShape':'one plain text node containing names, no actual tool cards'}

class Fake:
    def __init__(self):self.calls=[]
    def shell(self,command,**kwargs):
        self.calls.append(command)
        text='gone\n' if command.startswith('test ! -e ') else ''
        return subprocess.CompletedProcess(['NOT_EXECUTED'],0,text.encode(),b'')
    def run_as(self,command,**kwargs):raise AssertionError('unexpected run-as '+command)
fake=Fake();clean=app.cleanup(fake,{},str(case));assert clean['verdict']=='PASS'
assert any(s.startswith('rm -rf ') for s in fake.calls)
assert not any('owner' in s or 'readlink' in s for s in fake.calls)
results['public_workspace_cleanup_without_ownership']={'verdict':clean['verdict'],'commandsRecordedOnly':fake.calls,'destructiveCommandsExecuted':0}
exp={'serial':'AUDIT-SERIAL','packageName':'com.pipocket.pipoc.debug','candidateApkKind':'debug','candidateApkSha256':'a1'*32}
one=common.make_run('app-prepare',str(WORK/'run'),exp);two=common.make_run('app-capture',str(WORK/'run'),exp)
(case/'app-bundle.json').write_text(json.dumps({'runId':one['run_id'],'nonce':one['nonce'],'workspace':app.user_workspace(one['run_id'])}),encoding='utf8')
try:app.capture(Fake(),exp,two,str(case));raise AssertionError('mismatch was not rejected')
except common.InputRejected as error:results['normal_stage_identity_mismatch']={'prepareRunId':one['run_id'],'captureRunId':two['run_id'],'exception':str(error),'deviceActions':0}

# Project actual event shape: kind/commentInserted are logged only on disposition,
# not on tool_result; the verifier reads them on tool_result instead.
actual_shape=copy.deepcopy(ev)
for e in actual_shape:
    if e['type']=='tool_result' and e['data'].get('toolName')=='lens_diagnostic_mark':
        e['data'].pop('kind',None);e['data'].pop('commentInserted',None)
shape=events_mod.verify_matrix(actual_shape,initial)
assert shape['verdict']=='FAILED' and not shape['checks']['mark:deferKeptBytes'] and not shape['checks']['mark:suppressWroteComment']
results['real_fixture_mark_shape_rejected']={'verdict':shape['verdict'],'defer':shape['checks']['mark:deferKeptBytes'],'suppress':shape['checks']['mark:suppressWroteComment'],'scope':'Original positive test vector projected to fields actually emitted by matrix-faux tool_result; separate disposition events retained'}

js=WORK/'node';(js/'node_modules/@earendil-works/pi-ai').mkdir(parents=True)
(js/'package.json').write_text('{"type":"module"}',encoding='utf8')
pkg=js/'node_modules/@earendil-works/pi-ai'
(pkg/'package.json').write_text('{"type":"module","exports":"./index.js"}',encoding='utf8')
(pkg/'index.js').write_text("export const createFauxCore=()=>({api:'audit',models:[{id:'audit'}],setResponses(){},streamSimple(){}});export const fauxAssistantMessage=(v)=>v;export const fauxToolCall=(n,a)=>({n,a});",encoding='utf8')
shutil.copyfile(SOURCE/'ds6/fixture/fresh-faux.ts',js/'fresh-faux.ts')
shutil.copyfile(SOURCE/'ds6/fixture/sample.initial.ts',js/'sample.initial.ts');shutil.copyfile(SOURCE/'ds6/fixture/sample.initial.ts',js/'sample.ts')
(js/'run.mjs').write_text("import fixture from './fresh-faux.ts';fixture({registerProvider(){},on(){}});",encoding='utf8')
env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
env.update(DS6_PROJECT_ROOT=str(js),DS6_RUN_ID=run_id,DS6_RUN_NONCE=nonce,DS6_FRESH_STAGE='defer')
p=subprocess.run(['D:/Programs/nodejs/node.exe',str(js/'run.mjs')],cwd=js,env=env,capture_output=True,timeout=10)
(OUT/'DS2-R1-FRESH-INIT.stderr').write_bytes(p.stderr)
assert p.returncode!=0 and b'ReferenceError: stage is not defined' in p.stderr
results['fresh_fixture_initialization_failure']={'exit':p.returncode,'error':'ReferenceError: stage is not defined','stageEnvironmentWasSet':'defer','scope':'Actual unchanged fixture import/function executed against minimal synthetic pi-ai API shim; no provider/tool/model/device request'}
(OUT/'DS2-R1-SCRIPT-PROOFS.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'witnesses':5,'deviceActions':0,'workRoot':str(WORK),'wrongParentPassed':True,'normalPrepareCaptureRejected':True,'freshStageUndefined':True}))