#!/usr/bin/env python3
"""Host-only identity and safety checks; never invokes ADB."""
import importlib.util,json,os,shutil,subprocess,sys,uuid
from pathlib import Path
from unittest.mock import patch
here=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('probe',here/'device_spawn_probe_v2.py')
p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
apk=here.parent.parent/'lifecycle/pipocket-ds2r6-lifecycle-integration-debug.apk'
apksha='25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc'
pkg='com.pipocket.pipoc.codexlifecycle.debug';uid=10218;pid=101;start='12345';nonce='a'*32
private='/data/user/0/'+pkg+'/files/ds2-node-probe-'+nonce
def stat(n,ppid,st):
    fields=['S',str(ppid)]+['1']*18;fields[19]=st
    return (str(n)+' (pi) '+' '.join(fields)).encode()
class Fake:
    serial='emulator-5610'
    def __init__(self):self.bad_uid=False;self.bad_cmd=False;self.bad_generation=False
    def run(self,*args,data=None):
        if args==('shell','ps -A -o UID,PID,PPID,ARGS'):
            return b'UID PID PPID ARGS\nu0_a218 101 77 probe\nu0_a218 102 101 child\n'
        assert args[:4]==('exec-out','run-as',pkg,'cat')
        name=args[4]
        if name=='/proc/101/stat':return stat(101,77,'999' if self.bad_generation else start)
        if name=='/proc/102/stat':return stat(102,101,'12346')
        if name=='/proc/101/status':return ('Uid:\t%d\t%d\n'%((uid+1 if self.bad_uid else uid,)*2)).encode()
        if name=='/proc/101/cmdline':return b'wrong' if self.bad_cmd else ('libnode\x00'+private+'/probe.cjs\x00'+nonce+'\x00').encode()
        raise AssertionError(name)
checks=[]
def check(name,fn):
    try:
        if fn() is False:raise AssertionError('false')
        checks.append({'name':name,'pass':True})
    except Exception as e:checks.append({'name':name,'pass':False,'error':repr(e)})
def rejects(fn):
    try:fn()
    except (ValueError,RuntimeError,FileExistsError):return True
    return False
base=Path(os.environ['PI_ANDROID_WORKSPACE_ROOT']).resolve(strict=True)
work=base/('lead-device-spawn-host-'+uuid.uuid4().hex);work.mkdir()
fake=Fake()
check('fixture_byte_identity',lambda:p.prep.sha(p.FIXTURE.read_bytes())==p.FIXTURE_SHA)
check('actual_apk_native_member_identity',lambda:p.artifact_identity(apk,apksha,'arm64')=='a0d21a1589312919114b24a5cc520c30ab7f26f9985b3f0c643c153172ebd1e6')
check('wrong_apk_rejected',lambda:rejects(lambda:p.artifact_identity(apk,'f'*64,'arm64')))
check('owned_unique_output',lambda:p.exclusive_output(work/'capture')==work/'capture' and rejects(lambda:p.exclusive_output(work/'capture')))
check('output_outside_d_rejected',lambda:rejects(lambda:p.exclusive_output(here.parent/'out-of-scope')))
check('bound_process_and_child_identity',lambda:p.process_snapshot(fake,pkg,pid,start,uid,private,nonce)['children']==[{'pid':102,'ppid':101,'starttime':'12346','args_sha256':p.prep.sha(b'child')}])
fake.bad_uid=True;check('foreign_uid_rejected',lambda:rejects(lambda:p.process_snapshot(fake,pkg,pid,start,uid,private,nonce)));fake.bad_uid=False
fake.bad_cmd=True;check('foreign_command_rejected',lambda:rejects(lambda:p.process_snapshot(fake,pkg,pid,start,uid,private,nonce)));fake.bad_cmd=False
fake.bad_generation=True;check('reused_pid_rejected',lambda:rejects(lambda:p.process_snapshot(fake,pkg,pid,start,uid,private,nonce)))
host_rows=[json.loads(line) for line in (here.parent/'checks/SPAWN-PROBE-HOST.jsonl').read_bytes().splitlines()]
check('real_host_complete_only_with_identity',lambda:p.classify_run(host_rows,0,True)['verdict']=='COMPLETE')
check('no_first_event_never_success',lambda:p.classify_run([],0,True)['verdict']=='INCOMPLETE')
check('nonzero_launcher_is_failure',lambda:p.classify_run(host_rows,1,True)['verdict']=='FAILED')
check('no_terminal_is_incomplete',lambda:p.classify_run(host_rows[:-1],0,True)['verdict']=='INCOMPLETE')
check('no_process_identity_is_incomplete',lambda:p.classify_run(host_rows,0,False)['verdict']=='INCOMPLETE')
check('live_launcher_is_incomplete',lambda:p.classify_run(host_rows,None,True)['verdict']=='INCOMPLETE')
def full_controlled_run():
    operations=[]; info={'nonce':None,'reads':0};out=work/'full-run'
    class FakePopen:
        pid=999
        def __init__(self,argv,**kwargs):
            operations.append(argv);match=p.re.search(r'ds2-node-probe-([a-f0-9]{32})',argv[-1]);info['nonce']=match.group(1)
        def poll(self):return None
        def wait(self,timeout=None):return 0
    def fake_run(argv,**kwargs):
        operations.append(argv);info['reads']+=1
        if info['reads']==1:return subprocess.CompletedProcess(argv,42,b'',b'')
        return subprocess.CompletedProcess(argv,0,(here.parent/'checks/SPAWN-PROBE-HOST.jsonl').read_bytes(),b'')
    def fake_run_as(adb,package,cmd,data=None):
        operations.append(cmd)
        if cmd.startswith('sha256sum '):return 'a0d21a1589312919114b24a5cc520c30ab7f26f9985b3f0c643c153172ebd1e6 file'
        if cmd=='readlink -f files':return '/data/user/0/'+pkg+'/files'
        if cmd.startswith('readlink -f files/'):return '/data/user/0/'+pkg+'/'+cmd[len('readlink -f '):]
        if cmd.startswith('mkdir '):return ''
        raise AssertionError(cmd)
    argv=['probe','--adb','unused','--serial','emulator-5610','--package',pkg,'--apk',str(apk),'--apk-sha256',apksha,'--abi','arm64','--out',str(out),'--observe-seconds','5']
    with patch.object(sys,'argv',argv), patch.object(p.prep,'validate_device',return_value={'apk_path':'/data/app/xx/base.apk','uid':uid}), patch.object(p.prep,'remote_state',return_value='ABSENT'), patch.object(p.prep,'run_as',side_effect=fake_run_as), patch.object(p.prep,'exclusive_write'), patch.object(p.subprocess,'Popen',FakePopen), patch.object(p.subprocess,'run',side_effect=fake_run), patch.object(p.time,'sleep',lambda _:None), patch.object(p,'process_snapshot',return_value={'pid':101,'starttime':'12345','children':[]}):
        p.main()
    end=json.loads((out/'observation-end.json').read_text())
    safe=all('force-stop' not in str(op) and ' kill ' not in str(op) for op in operations)
    uses_node_libs=any('LD_LIBRARY_PATH=' in str(op) and '/node_libs' in str(op) for op in operations)
    return safe and uses_node_libs and end['result']['verdict']=='COMPLETE' and end['device_process_cleanup']=='NOT ATTEMPTED' and len(list(out.glob('*-events.jsonl')))==1 and len(list(out.glob('*-waiting.json')))==1 and len(list(out.glob('*-process.json')))==1
check('controlled_full_deploy_wait_capture_without_device',full_controlled_run)
out=here.parent/'checks/DEVICE-SPAWN-PROBE-V2-HOST.json'
with out.open('x',encoding='utf8') as f:json.dump({'classification':'HOST CONTROLLED; no ADB','checks':checks},f,indent=2);f.write('\n')
if work.resolve().parent!=base:raise RuntimeError('bad root')
shutil.rmtree(work)
with (here.parent/'checks/DEVICE-SPAWN-PROBE-V2-HOST-CLEANUP.json').open('x',encoding='utf8') as f:json.dump({'root':str(work),'absent_after':not work.exists()},f,indent=2);f.write('\n')
print(json.dumps({'checks':checks,'out':str(out)},indent=2))
raise SystemExit(0 if all(c['pass'] for c in checks) else 1)
