from pathlib import Path
import datetime,json,subprocess
base=Path(__file__).resolve().parent;out=base/'phone'
adb='D:/Android/sdk/platform-tools/adb.exe';serial='3B1647011PA00000';pkg='com.pipocket.pipoc.debug'
expected='c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6'
record={'at':datetime.datetime.now().astimezone().isoformat(),'phone':serial,'tabletTouched':False,'configuration':'Fresh isolated debug only; no formal App configuration read or changed'}
def call(label,args,required=True):
    cmd=[adb,'-s',serial,*map(str,args)];p=subprocess.run(cmd,capture_output=True,timeout=60)
    with (out/'commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'name':label,'argv':cmd,'exit':p.returncode})+'\n')
    if required:p.check_returncode()
    return p
path=call('cleanup-package-path',['shell','pm','path',pkg]).stdout.decode().strip()
assert path.startswith('package:') and '\n' not in path
digest=call('cleanup-apk-sha256',['shell','sha256sum',path.removeprefix('package:')]).stdout.decode().split()[0]
assert digest==expected
record['installedSha256']=digest
call('cleanup-debug-stop',['shell','am','force-stop',pkg])
record['probeFiles']=[]
for name in ['files/pihome/extensions/probe-direct-c3.ts','files/probe-c1-r2-image.png']:
    call('cleanup-owned-probe',['shell','run-as',pkg,'rm','-f',name])
    exists=call('cleanup-probe-reread',['shell','run-as',pkg,'test','-e',name],False).returncode==0
    record['probeFiles'].append({'path':name,'remaining':exists});assert not exists
prior=(out/'ime-baseline.txt').read_text(encoding='utf8').strip()
assert prior=='com.iflytek.inputmethod/.FlyIME'
call('cleanup-ime-restore',['shell','ime','set',prior])
actual=call('cleanup-ime-reread',['shell','settings','get','secure','default_input_method']).stdout.decode().strip()
assert actual==prior;record['inputMethodRestored']=actual
call('cleanup-reverse',['reverse','--remove','tcp:18876'])
reverse=call('cleanup-reverse-reread',['reverse','--list']).stdout.decode()
assert 'tcp:18876' not in reverse;record['ownedReverseAbsent']=True
removed=call('cleanup-debug-uninstall',['uninstall',pkg]);assert b'Success' in removed.stdout
remaining=call('cleanup-debug-reread',['shell','pm','path',pkg],False).stdout.decode().strip()
assert not remaining;record['debugPackageAbsent']=True
(out/'CLEANUP.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf8')
owner=json.loads((base/'DEVICE-OWNERSHIP.json').read_text(encoding='utf8'))
owner['phone']['status']='RELEASED';owner['phone']['releasedAt']=record['at'];owner['phone']['evidence']=str(out/'CLEANUP.json')
(base/'DEVICE-OWNERSHIP.json').write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(record,ensure_ascii=False))
