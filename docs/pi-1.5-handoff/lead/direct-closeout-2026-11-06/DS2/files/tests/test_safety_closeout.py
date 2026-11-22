from pathlib import Path
import json, os, subprocess, sys, tempfile

import argparse
parser=argparse.ArgumentParser(description='No-device direct-closeout safety checks; actual runner plus fake transport')
parser.add_argument('--out',required=True)
args=parser.parse_args()
candidate=Path(__file__).resolve().parents[1]
out=Path(args.out).resolve()
if not Path(args.out).is_absolute() or out.exists() or out.is_relative_to(candidate):
    parser.error('--out must be a new absolute directory outside the delivery tree')
out.mkdir(parents=True)
work=out
(work/'test-temp').mkdir()
os.environ['TEMP']=os.environ['TMP']=str(work/'test-temp')
tempfile.tempdir=str(work/'test-temp')
sys.dont_write_bytecode=True
sys.path.insert(0,str(candidate/'tests/support'))
sys.path.insert(0,str(candidate/'ds6'))
import app_e2e as E
import ds6_app_runner as app
import ds6_common as common

tag='green'
results={'scope':'SIMULATED transport rejection witnesses; actual unchanged/patched script entrypoints; no real ADB or device', 'tag':tag}

class AliasDev:
    def __init__(self):self.data={};self.dirs=set();self.calls=[]
    def shell(self,command,stdin=None,**kw):
        self.calls.append(command)
        cmd=command.replace("'",'')
        stdout=b''
        if cmd.startswith('mkdir -p '): self.dirs.add(cmd[9:])
        elif cmd.startswith('readlink -f '): stdout=(cmd[12:].replace('/sdcard','/storage/emulated/0',1)+'\n').encode()
        elif cmd.startswith('test -e '):stdout=b'no\n'
        elif cmd.startswith('cat > '):self.data[cmd[6:]]=stdin
        elif cmd.startswith('cat '):stdout=self.data.get(cmd[4:],b'')
        else: raise AssertionError(command)
        return subprocess.CompletedProcess(['FAKE'],0,stdout,b'')
series={'run_id':'owned-run','seriesId':'owned-series','nonce':'nonce','packageName':E.PACKAGE,'serial':'FAKE','apkSha256':'a'*64}
dev=AliasDev()
try:
    canonical=app.prepare_public_workspace(dev,series,str(work))
    results['canonicalPublicStorage']={'accepted':True,'workspaceReal':canonical['workspaceReal']}
except common.Blocked as error:results['canonicalPublicStorage']={'accepted':False,'error':str(error)}

sim=E.Sim('fresh-owner-redgreen')
try:
    prep=sim.run_stage('prepare',extra=['--series-fresh','--fresh-label','A','--fresh-stage','defer'])
    assert prep['verdict']=='PASS',prep
    bundle=sim.bundle();ws=bundle['workspace']
    prepared=sim.series();prepared['labels']['A']['captured']=True
    sim.write_json(os.path.join(sim.out,'app-series.json'),prepared)
    old_identity=sim.vm_read(ws+'/run-id.txt')
    owner=json.loads(sim.vm_read(ws+'/.ds6-owner.json'));owner['nonce']='someone-else'
    sim.vm_write(ws+'/.ds6-owner.json',json.dumps(owner).encode())
    report=sim.run_stage('prepare',extra=['--series-fresh','--fresh-label','B','--fresh-stage','observe'])
    results['freshPrepareOwnerDrift']={'verdict':report['verdict'],'identityUnchanged':sim.vm_read(ws+'/run-id.txt')==old_identity}
finally:sim.close()

sim=E.Sim('cleanup-remote-redgreen')
try:
    assert sim.run_stage('prepare')['verdict']=='PASS'
    victim=app.USER_WS_PREFIX+'/other-owned-series-not-ours.txt'
    sim.vm_write(victim,b'OTHER SERIES DO NOT DELETE')
    sim.write_json(os.path.join(sim.out,'app-capture.json'),{'dumps':[{'remote':victim}]})
    before=len(sim.destructive_calls())
    report=sim.run_stage('cleanup')
    results['cleanupForeignRemote']={'verdict':report['verdict'],'victimStillExists':sim.vm_exists(victim),'newDestructiveCalls':len(sim.destructive_calls())-before}
finally:sim.close()

sim=E.Sim('foreground-prefix-redgreen',foreground='mCurrentFocus=Window{1 u0 '+E.PACKAGE+'.foreign/.Main}')
try:
    report=sim.run_stage('prepare')
    results['foregroundPackageCollision']={'verdict':report['verdict'],'newDestructiveCalls':len(sim.destructive_calls())}
finally:sim.close()

sim=E.Sim('parent-prefix-redgreen')
try:
    assert sim.run_stage('prepare')['verdict']=='PASS'
    summary=sim.run_harness('matrix-faux.ts',sim.bundle()['workspace'])
    sim.set_engine(summary['pid'],parent_cmdline=E.PACKAGE+'.foreign')
    report=sim.run_stage('capture')
    results['parentPackageCollision']={'verdict':report['verdict']}
finally:sim.close()

plain='<hierarchy>'+''.join('<node class="android.view.View" text="'+name+'" content-desc="" bounds="[40,'+str(100+i*100)+'][1040,'+str(180+i*100)+']" />' for i,name in enumerate(app.TOOL_NAMES))+'</hierarchy>'
# Construct the exact product semantic label shape from C3 ui/chat.dart.
semantic='<hierarchy>'+''.join('<node class="android.view.View" text="" content-desc="工具 '+name+'，执行成功，耗时 0.1" bounds="[40,'+str(100+i*100)+'][1040,'+str(180+i*100)+']" />' for i,name in enumerate(app.TOOL_NAMES))+'</hierarchy>'
display={'screenshot':[1080,2400]}
results['thirteenPlainTextNodes']={'accepted':app.ui_card_checks([plain],app.TOOL_NAMES,display)['allToolCardsInUi']}
results['actualSemanticShape']={'accepted':app.ui_card_checks([semantic],app.TOOL_NAMES,display)['allToolCardsInUi']}

(out/('SCRIPT-PROBES-'+tag+'.json')).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(results,ensure_ascii=False))
if tag=='green':
    assert results['canonicalPublicStorage']['accepted']
    assert results['freshPrepareOwnerDrift']['verdict'] in ['BLOCKED','REJECTED_INPUT'] and results['freshPrepareOwnerDrift']['identityUnchanged']
    assert results['cleanupForeignRemote']['verdict'] in ['BLOCKED','REJECTED_INPUT'] and results['cleanupForeignRemote']['victimStillExists'] and results['cleanupForeignRemote']['newDestructiveCalls']==0
    assert results['foregroundPackageCollision']['verdict']=='BLOCKED'
    assert results['parentPackageCollision']['verdict']=='BLOCKED'
    assert not results['thirteenPlainTextNodes']['accepted'] and results['actualSemanticShape']['accepted']

# A persisted host output path must not redirect later save_series calls.
guard_root=Path(tempfile.mkdtemp(prefix='input-guards-',dir=work/'test-temp'))
exp={'serial':'FAKE','packageName':E.PACKAGE,'candidateApkKind':'debug','candidateApkSha256':'a'*64}
current=common.make_series(exp,str(guard_root))
current['outDir']=str(guard_root/'must-not-be-created')
common.save_json(str(guard_root/common.SERIES_FILE),current)
loaded=common.load_series(str(guard_root),exp)
assert loaded['outDir']==str(guard_root)
common.save_series(loaded)
assert not (guard_root/'must-not-be-created').exists()
for value in ['../foreign','/absolute','..','\\foreign']:
    broken=dict(loaded,run_id=value)
    common.save_json(str(guard_root/common.SERIES_FILE),broken)
    try:
        common.load_series(str(guard_root),exp)
        raise AssertionError('unsafe series accepted: '+value)
    except common.InputRejected:pass
for value in ['../foreign.png','/absolute.png','..\\foreign.png']:
    try:
        app.saved_artifact(str(guard_root),value)
        raise AssertionError('foreign artifact accepted: '+value)
    except common.InputRejected:pass
print('input/host-artifact guards passed; zero device actions')
