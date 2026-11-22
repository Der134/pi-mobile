"""Bounded no-device review of the delivered DS3 script logic; no product changes."""
from pathlib import Path
import contextlib,hashlib,importlib.util,io,json,sys,tempfile
from types import SimpleNamespace
from unittest.mock import patch

PROJECT=Path(__file__).resolve().parents[4]
TOOLS=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS3/tools'
OUT=Path(__file__).resolve().parent
WORK=Path(tempfile.mkdtemp(prefix='pipocket-review-ds3-'))
sys.path.insert(0,str(TOOLS))
sys.dont_write_bytecode=True
import ds3_device,device_gate,ds3_case_a,ds3_case_b
cfg={'deviceSerial':'3B1647011PA00000','package':'com.pipocket.pipoc.debug','apkSha256':'a'*64,'fakeModel':'c1-r2','evidenceRoot':str(WORK/'cases'),'gateStateRoot':str(WORK/'gate')}
focus='mCurrentFocus=Window{1 u0 com.pipocket.pipoc.debug/com.pipocket.pipocket.MainActivity}'
results={}

# Use actual archived UI nodes, not a new assumed shape.
real=PROJECT/'docs/pi-1.5-handoff/lead/direct-fixes/phone/sequence-error-final.json'
windows=json.loads(real.read_text(encoding='utf8'))
nodes=[n for w in windows if w.get('type')=='APPLICATION' for n in w.get('content',[])]
dev=ds3_device.Device(cfg['deviceSerial'],cfg['package'],WORK/'snapshot',cfg,WORK/'s-state')
dev.layout=lambda tag:{'nodes':nodes}
dev.assert_foreground=lambda tag:focus
snap=dev.snapshot('archived-ui')
results['archivedUiSnapshot']={'source':str(real.relative_to(PROJECT)),'sourceSha256':hashlib.sha256(real.read_bytes()).hexdigest(),'actualDescHasFinalTool':any('FINAL-C' in n.get('content-desc','') for n in nodes),'snapshotTextsHaveFinalTool':any('FINAL-C' in t for t in snap['texts']),'modelLabel':snap['modelLabel'],'providerButton':snap['providerButton']}

# A failed layout can consume a prior target; a successful focus read masks it.
dev=ds3_device.Device(cfg['deviceSerial'],cfg['package'],WORK/'stale',cfg,WORK/'stale-state')
stale=[{'type':'APPLICATION','content':[{'class':'android.widget.EditText','text':'C1R2 large'},{'class':'android.view.View','content-desc':'引擎已就绪：c1-r2 · off'},{'class':'android.widget.Button','content-desc':'probe-c1-r2'}]}]
(dev.evidence/'same-sendcheck.json').write_text(json.dumps(stale,ensure_ascii=False),encoding='utf8')
calls=[]
def fake_run(argv,**kwargs):
    calls.append(argv)
    if argv[0]==ds3_device.ANDROIDCLI:return SimpleNamespace(returncode=1,stdout=b'',stderr=b'deliberate CLI failure')
    if argv[0]==ds3_device.ADB and argv[-3:]==['shell','dumpsys','window']:return SimpleNamespace(returncode=0,stdout=focus.encode(),stderr=b'')
    raise AssertionError('Unexpected attempted command '+str(argv))
dev.apk_sha_cache=cfg['apkSha256']
with patch.object(ds3_device.subprocess,'run',fake_run):
    badsnap=dev.snapshot('same-sendcheck')
entry=dev.gate.gate_send('fresh-case','C1R2 large',badsnap)
results['failedLayoutStaleSendGate']={'cliFailures':sum(c[0]==ds3_device.ANDROIDCLI for c in calls),'actualLastCommand':dev.state.last_command(),'gateResult':entry['result'],'sentToDevice':False}

# Exercise the actual A/B control flow with an explicit simulated driver.
class FakeDevice:
    def __init__(self,serial,package,evidence_dir,config,state_dir):
        self.evidence=Path(evidence_dir);self.evidence.mkdir(parents=True,exist_ok=True)
        self.gate=SimpleNamespace(check_previous_settled=lambda:[])
        self.apk_sha_cache=None;self.typed='';self.config=config
    def run(self,name,args,**kw):return self.config['deviceSerial'].encode() if args==['devices'] else b''
    def assert_foreground(self,tag):return focus
    def installed_apk_sha(self):return self.config['apkSha256']
    def ime_state(self):return 'review-fake-ime'
    def screenshot(self,tag):return {'simulation':True,'tag':tag}
    def tap_desc(self,*args):return {}
    def tap_composer(self,*args):pass
    def clear_composer(self,*args):self.typed=''
    def type_text(self,tag,text):self.typed=text
    def send_gated(self,*args):return {'result':'allowed','simulation':True}
    def observe(self,*args,**kw):return []
    def scroll(self,*args):pass
    def meminfo(self,tag):return {'simulation':True}
    def layout(self,tag):
        label={'B6-nav-engine':'引擎','B6-stop-engine':'停止引擎','B6-start-engine':'启动引擎','B6-nav-chat':'聊天'}.get(tag)
        return {'nodes':[{'content-desc':label,'interactions':['CLICKABLE'],'bounds':'[0,0][10,10]'}] if label else []}
    def snapshot(self,tag):
        r={'text':self.typed,'texts':[],'stopGenerationVisible':False,'modelLabel':'c1-r2'}
        if tag.startswith('B3-partial'):r.update(texts=['partial-A','partial-B','partial-C'],stopGenerationVisible=True)
        elif tag.startswith('B5-settle'):r['texts']=['partial-A','partial-B','partial-C'] # zero images
        elif tag.startswith('B6-ready'):r['texts']=['引擎已就绪']
        elif tag.startswith(('B7-success-terminal','B8-error-terminal')):r['texts']=['FINAL-A','FINAL-B','FINAL-C']
        elif tag.startswith('B10-large-terminal'):r.update(texts=[],stopGenerationVisible=True)
        elif tag.startswith(('A6-terminal','A6-bottom')):r['texts']=['FINAL-A','FINAL-B','FINAL-C'] # no assistant final
        return r

cfgpath=WORK/'config.json';cfgpath.write_text(json.dumps(cfg),encoding='utf8')
for module,name in [(ds3_case_a,'A-no-assistant-final'),(ds3_case_b,'B-still-running')]:
    with patch.object(module,'Device',FakeDevice),patch.object(sys,'argv',[str(TOOLS/(module.__name__+'.py')),'--config',str(cfgpath),'--tag',name]),patch.object(module.time,'sleep',lambda _:None),contextlib.redirect_stdout(io.StringIO()):
        exitcode=module.main()
    recorded=json.loads((WORK/'cases'/name/'RESULT.json').read_text(encoding='utf8'))
    results[name]={'exit':exitcode,'status':recorded['status'],'classification':recorded['classification'],'terminal':next((r['detail'] for r in recorded['checkpoints'] if r['name'] in ['A6-terminal','B10-large']),None),'abortTerminal':next((r['detail'] for r in recorded['checkpoints'] if r['name']=='B5-abort-terminal'),None),'allInputsSimulated':True,'deviceActions':0}
assert results['failedLayoutStaleSendGate']['gateResult']=='allowed'
assert results['A-no-assistant-final']['status']=='PASS'
assert results['B-still-running']['status']=='PASS'
assert results['B-still-running']['classification']['B10-large']=='STILL_RUNNING'
record={'scope':'Static/script logic review using actual archived nodes plus explicitly simulated subprocess/UI control flow; zero device actions; these are rejection witnesses, not product pass evidence','workRoot':str(WORK),'scriptSources':{n:hashlib.sha256((TOOLS/n).read_bytes()).hexdigest() for n in ['device_gate.py','ds3_device.py','ds3_case_a.py','ds3_case_b.py']},'results':results}
(OUT/'DS3-SCRIPT-PROBES.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'reviewProofs':list(results),'workRoot':str(WORK),'deviceActions':0,'BStillRunningExit':results['B-still-running']['exit']},ensure_ascii=False))
