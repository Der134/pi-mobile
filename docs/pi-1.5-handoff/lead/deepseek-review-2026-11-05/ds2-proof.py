"""Read-only DS2 verifier counterexamples. All device calls are fake and recorded.

Input events and PNG/APK are existing real archived artifacts; no adb, device,
shell command, credential, external request or product implementation is run.
"""
from pathlib import Path
import contextlib,copy,hashlib,importlib.util,io,json,subprocess,sys,tempfile,zipfile

ROOT=Path(__file__).resolve().parents[4]
OUT=Path(__file__).resolve().parent
DS2=ROOT/'docs/pi-1.5-handoff/deepseek-workers/DS2'
sys.path.insert(0,str(DS2/'ds6'))
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,DS2/'ds6'/file)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result);return result
rpc=module('ds2_review_rpc','ds6_lens_rpc.py')
pre=module('ds2_review_pre','ds6_preflight.py')
assets=module('ds2_review_assets','ds6_lens_assets.py')
events_path=ROOT/'docs/pi-1.5-handoff/lead/direct-fixes/C2-matrix/host-canonical-v2/matrix-events.jsonl'
raw_events=events_path.read_bytes()
events=[json.loads(line) for line in raw_events.decode('utf8').splitlines()]
initial=events[-1]['data']['sampleSha256']
proofs={'safety':'NO_REAL_DEVICE_CALLS; methods below receive in-memory recorded fake transport only',
        'sourceEvents':str(events_path),'sourceEventsSha256':hashlib.sha256(raw_events).hexdigest()}
proofs['old_events_accepted_as_fresh']=rpc.verify_fresh(copy.deepcopy(events),initial)
assert proofs['old_events_accepted_as_fresh']['checks']['verdict']=='PASS'
failed=copy.deepcopy(events)
count=0
for event in failed:
    if event['type']=='tool_result':
        event['data']['event']['isError']=True
        event['data']['event']['content']=[{'type':'text','text':'Controlled counterexample: tool failed'}]
        count+=1
proofs['failed_tool_events_accepted']=rpc.verify_matrix(failed,initial)
proofs['failed_tool_events_accepted']['injectedErrorCount']=count
assert proofs['failed_tool_events_accepted']['checks']['verdict']=='PASS'

class FakeDevice:
    def __init__(self):self.commands=[]
    def run_as(self,cmd,timeout=90,stdin=None):
        self.commands.append({'command':cmd,'stdinBytes':len(stdin) if stdin else 0})
        if cmd.startswith('cat ') and 'matrix-events.jsonl' in cmd:output=raw_events
        elif cmd.startswith('sha256sum '):output=(initial+'  sample.ts\n').encode()
        else:output=b''
        return subprocess.CompletedProcess(['NOT_EXECUTED',cmd],0,output,b'')
fake=FakeDevice();oldtime=rpc.time.sleep;rpc.time.sleep=lambda seconds:None
paths={'workspace':'/not-executed/review','files':'/not-executed/files','piHome':'/not-executed/pihome',
       'lensIndex':'/not-executed/lens/dist/index.js','lensTools':'/not-executed/tools',
       'native':'/NOT_EXECUTED/libnode.so','cli':'/NOT_EXECUTED/cli.js'}
try:reused=rpc.launch(fake,paths,'fresh',timeout=1)
finally:rpc.time.sleep=oldtime
assert not reused['timedOut']
proofs['launch_accepted_preexisting_final']={'timedOut':reused['timedOut'],'eventCount':len(reused['events']),
 'proof':'Fake transport returned only the old host archive; no new process or event existed',
 'commands':fake.commands}
fake_path=FakeDevice();rpc.prepare(fake_path,{},dict(paths,workspace='/'))
assert fake_path.commands[0]['command'].startswith('rm -rf / ')
proofs['unbounded_workspace_delete_command']={'noCommandExecuted':True,'firstCommand':fake_path.commands[0]['command']}

with zipfile.ZipFile(ROOT/'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/C2-INCOMPLETE-OVERLAY.zip') as z:
    manifest=json.loads(z.read('app/assets/engine/lens-assets-manifest.json'))
sample_rel=next(iter(manifest['files']))
assert '.installed' not in manifest['files'] and len(manifest['files'])==1678
class FakeAssets:
    package='com.pipocket.pipoc.debug'
    def shell(self,command,**kwargs):
        assert command=='pm path '+self.package
        return subprocess.CompletedProcess(['NOT_EXECUTED'],0,b'package:/data/app/owned/base.apk\n',b'')
    def run_as(self,command,**kwargs):
        if command.startswith('ls -d files/pipocket-lens-assets '):data=b'files/pipocket-lens-assets\n'
        elif command.startswith('cat files/pipocket-lens-assets/.installed '):data=b'{"assetVersion":2,"files":1678}'
        elif command=='find files/pipocket-lens-assets -type f | wc -l':data=b'1679\n'
        elif command.startswith('cd files/pipocket-lens-assets && find .'):data=('./'+sample_rel+'\n').encode()
        elif command.startswith('sha256sum files/pipocket-lens-assets/'):data=(manifest['files'][sample_rel]+'  entry\n').encode()
        elif command.startswith('sha256sum /data/app/owned/lib/arm64/libast_grep.so '):data=(manifest['nativeSha256']+'  native\n').encode()
        elif command.startswith('ls -l files/pipocket-lens-bin '):data=b''
        elif command.startswith('readlink -f files/pipocket-lens-bin/'):data=b'/data/app/owned/lib/arm64/libast_grep.so\n'
        elif command.startswith('ls -d files/.pipocket-lens-assets-old-'):data=b''
        else:raise AssertionError(command)
        return subprocess.CompletedProcess(['NOT_EXECUTED'],0,data,b'')
inspection=assets.mode_inspect(FakeAssets(),{'lensBundleFiles':1678,'nativeLibSha256':manifest['nativeSha256'],'lensManifestVersion':2},manifest['files'])
assert inspection['verdict']=='FAILED' and inspection['fileCountMatches'] is False
proofs['valid_install_rejected_due_to_marker_count']={k:inspection[k] for k in ['fileCount','expectedFiles','fileCountMatches','sampleMismatched','nativeMatchesExpected','linksPointToNative','markerVersion','verdict']}

from ds6_common import load_expect
with tempfile.TemporaryDirectory(prefix='ds2-verifier-audit-') as temp:
    temp=Path(temp)
    exp=json.loads((DS2/'ds6/EXPECTED.template.json').read_text(encoding='utf8'))
    apk=ROOT/'docs/pi-1.5-handoff/C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk'
    exp['candidateApkSha256']=hashlib.sha256(apk.read_bytes()).hexdigest()
    exp['candidateApkKind']='debug';exp['fixtureWorkspace']='/'
    expect=temp/'EXPECTED.json';expect.write_text(json.dumps(exp),encoding='utf8')
    accepted=load_expect(expect)
    proofs['expect_accepts_unsafe_workspace_and_empty_cli_hashes']={
        'fixtureWorkspace':accepted['fixtureWorkspace'],'engineCliSha256':accepted['engineCliSha256'],
        'libnodeSha256':accepted['libnodeSha256']}
    png=(ROOT/'docs/pi-1.5-handoff/lead/direct-fixes/phone/large-first-final.png').read_bytes()
    package='com.pipocket.pipoc.debug'
    class FakePreflight:
        def __init__(self,*args):self.calls=[]
        def run(self,args,**kwargs):
            self.calls.append(args)
            output=b'List of devices attached\nreview-device\tdevice\n' if args==['devices'] else b''
            return subprocess.CompletedProcess(['NOT_EXECUTED'],0,output,b'')
        def prop(self,key):return 'review-only'
        def shell(self,cmd,**kwargs):
            self.calls.append(cmd)
            if cmd.startswith('pm path '):output=b'package:/data/app/UNRELATED_INSTALLED_BYTES/base.apk\n'
            elif cmd.startswith('dumpsys package '):output=b'versionName=UNRELATED_VERSION versionCode=1\n'
            elif cmd.startswith('dumpsys window'):output=('mCurrentFocus=Window{ '+package+'/MainActivity }').encode()
            elif cmd=='screencap -p':output=png
            elif cmd=='wm size':output=b'Physical size:1440x3168\n'
            else:raise AssertionError('Unexpected read '+cmd)
            return subprocess.CompletedProcess(['NOT_EXECUTED'],0,output,b'')
        def dump_calls(self,name):
            (temp/name).write_text(json.dumps(self.calls),encoding='utf8');return str(temp/name)
    old_device,old_find=pre.Device,pre.find_adb;pre.Device=FakePreflight;pre.find_adb=lambda value:'NOT_EXECUTED'
    argv=sys.argv;sys.argv=['preflight','--serial','review-device','--package',package,'--apk',str(apk),
                           '--expect',str(expect),'--phase','counterexample','--out',str(temp/'result.json')]
    try:
        with contextlib.redirect_stdout(io.StringIO()):exit_code=pre.main()
    finally:pre.Device=old_device;pre.find_adb=old_find;sys.argv=argv
    result=json.loads((temp/'result.json').read_text(encoding='utf8'))
    assert exit_code==0 and result['verdict']=='PASS'
    proofs['unrelated_installed_apk_accepted']={'exit':exit_code,'verdict':result['verdict'],
        'installedPmPath':result['package']['pmPath'],'installedVersion':result['package']['dumpsys'],
        'localExpectedSha256':exp['candidateApkSha256'],
        'proof':'Only local APK was hashed; installed bytes were never requested or compared'}
    proofs['auditTempRemoved']=str(temp)
assert not temp.exists()
(OUT/'DS2-PROOFS.json').write_text(json.dumps(proofs,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'oldEventsPassFresh':True,'failedToolsPassMatrix':True,'oldFinalEndsNewRun':True,
                  'unsafeRmCommandGeneratedButNotExecuted':True,'installedMismatchNotChecked':True,
                  'temporaryDirectoryRemoved':True},ensure_ascii=False))
