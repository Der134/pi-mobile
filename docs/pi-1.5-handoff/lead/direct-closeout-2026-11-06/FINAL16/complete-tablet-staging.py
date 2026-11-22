from pathlib import Path
import hashlib
import json
import subprocess
import uuid

out = Path(__file__).resolve().parent
project = out.parents[4]
device = out / 'tablet'
meta = json.loads((device / 'SERVER-START.json').read_text())
assert meta['package'] == 'com.pipocket.pipoc.lead.debug' and meta['localPort'] == 18886
pid = meta['serverPid']
check = subprocess.run(['powershell','-NoProfile','-Command',f'(Get-CimInstance Win32_Process -Filter "ProcessId={pid}").CommandLine'],capture_output=True,text=True)
assert check.returncode == 0 and meta['serverScript'] in check.stdout
adb, serial, pkg = 'D:/Android/sdk/platform-tools/adb.exe', meta['serial'], meta['package']
commands = []
def run(tail, data=None):
    argv = [adb, '-s', serial, *tail]
    p = subprocess.run(argv,input=data,capture_output=True,timeout=60)
    commands.append({'argv':argv,'exit':p.returncode,'inputSha256':hashlib.sha256(data).hexdigest() if data is not None else None,'stdoutSha256':hashlib.sha256(p.stdout).hexdigest()})
    (device/'STAGING-FINAL-COMMANDS.json').write_text(json.dumps(commands,indent=2),encoding='utf8')
    assert p.returncode == 0,p.stderr
    return p.stdout
support = run(['shell','run-as',pkg,'pwd']).decode().strip()+'/files'
assert support == '/data/user/0/'+pkg+'/files'
assert 'probe-engine16-owner.json' not in run(['shell','run-as',pkg,'ls','files']).decode().split()
probe_source = project/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts'
probe = probe_source.read_text().replace('http://127.0.0.1:18765/v1','http://127.0.0.1:18886/v1').encode()
first = run(['exec-out','run-as',pkg,'cat','files/probe-fixtures/probe-engine16.ts'])
(device/'TRANSFER-FIRST-CHECK.json').write_text(json.dumps({'inputSha256':hashlib.sha256(probe).hexdigest(),'readBackSha256':hashlib.sha256(first).hexdigest(),'fileWasExact':first==probe,'failure':'shell -T tee stdout equality assertion; no model send or App launch at this point','correction':'exec-in raw transport and exec-out exact-byte readback'},indent=2),encoding='utf8')
remote = '/data/local/tmp/probe-engine16-' + uuid.uuid4().hex
local = Path(meta['serverScript']).parent / 'transfer-files'
local.mkdir()
run(['shell','mkdir',remote])
(device/'TRANSFER-OWNER.json').write_text(json.dumps({'remoteRoot':remote,'localRoot':str(local),'package':pkg,'serial':serial,'owner':'leader-direct-closeout-2026-11-06'},indent=2),encoding='utf8')
def transfer(name,data):
    source = local / Path(name).name
    source.write_bytes(data)
    target = remote + '/' + source.name
    run(['push',str(source),target])
    run(['shell','run-as',pkg,'cp',target,name])
test = bytes(range(256)) * 257
transfer('files/probe-fixtures/probe-transport.bin',test)
assert run(['exec-out','run-as',pkg,'cat','files/probe-fixtures/probe-transport.bin']) == test
settings = {'defaultThinkingLevel':'off','defaultProvider':'probe-c1-r2','defaultModel':'c1-r2','packages':['npm:@juicesharp/rpiv-ask-user-question@2.15.0','npm:@juicesharp/rpiv-todo@2.15.0','npm:pi-lens@4.4.8','npm:pi-powerline-footer@0.22.0','npm:pi-subagents@0.84.0','npm:pi-web-access@0.46.0']}
extra = {'extensions':[support+'/probe-fixtures/probe-engine16.ts'],'env':{'PI_OFFLINE':'1','PI_SKIP_VERSION_CHECK':'1','C1_MULTI_IMAGE':support+'/probe-fixtures/image.png'}}
image = project/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png'
files = {'files/probe-fixtures/probe-engine16.ts':probe,'files/probe-fixtures/image.png':image.read_bytes(),'files/pihome/settings.json':json.dumps(settings).encode(),'files/pihome/engine_args.json':json.dumps(extra).encode(),'files/probe-engine16-owner.json':json.dumps({'owner':'leader-direct-closeout-2026-11-06','serial':serial,'apkSha256':json.loads((device/'INSTALL.json').read_text())['installedSha256']}).encode()}
written=[]
for name,data in files.items():
    transfer(name,data)
    assert run(['exec-out','run-as',pkg,'cat',name]) == data,name
    written.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
before = run(['reverse','--list']).decode()
assert 'tcp:18886' not in before
run(['reverse','tcp:18886','tcp:18886'])
original = project/'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs'
record = {**meta,'supportPath':support,'files':written,'transferOwner':json.loads((device/'TRANSFER-OWNER.json').read_text()),'serverScriptSha256':hashlib.sha256(Path(meta['serverScript']).read_bytes()).hexdigest(),'originalServerSha256':hashlib.sha256(original.read_bytes()).hexdigest(),'responseGenerationUnchanged':True,'loggingDifference':'Only request/response metadata archived','priorReverseList':before,'ownedReverse':'tcp:18886','scope':'Fresh isolated debug package only; fake provider and fixed six packages selected; zero real keys or paid requests'}
(device/'FIXTURE.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps({'ready':True,'files':len(written),'transportByteProbe':True}))
