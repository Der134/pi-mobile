from pathlib import Path
import hashlib
import json
import os
import socket
import subprocess
import time

out = Path(__file__).resolve().parent
root = out.parent
project = root.parents[3]
work = Path(json.loads((root / 'TEMP.json').read_text())['root'])
device = out / 'tablet'
install = json.loads((device / 'INSTALL.json').read_text())
adb, serial, pkg = 'D:/Android/sdk/platform-tools/adb.exe', install['serial'], install['package']
commands = []
def run(tail, data=None, timeout=60):
    argv = [adb, '-s', serial, *tail]
    p = subprocess.run(argv, input=data, capture_output=True, timeout=timeout)
    commands.append({'argv': argv, 'exit': p.returncode, 'inputSha256': hashlib.sha256(data).hexdigest() if data else None})
    (device / 'STAGING-COMMANDS.json').write_text(json.dumps(commands, indent=2), encoding='utf8')
    assert p.returncode == 0, p.stderr
    return p.stdout
support = run(['shell', 'run-as', pkg, 'pwd']).decode().strip() + '/files'
assert support == '/data/user/0/' + pkg + '/files'
run(['shell', 'run-as', pkg, 'mkdir', '-p', 'files/pihome', 'files/probe-fixtures'])
assert 'probe-engine16-owner.json' not in run(['shell','run-as',pkg,'ls','files']).decode().split()
fixture = work / 'tablet-engine16-fixture'
fixture.mkdir()
port = 18886
with socket.socket() as s:
    s.bind(('127.0.0.1', port))
original = project / 'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs'
source = original.read_text()
old = "fs.appendFileSync(path.join(logDir,'requests.jsonl'),JSON.stringify({serial,mode,followup,url:req.url,body,response,deliberateDisconnect:mode==='interrupt'})+'\\n');"
new = "const event={serial,mode,followup,url:req.url,at:Date.now(),responseBytes:Buffer.byteLength(response),responseSha256:crypto.createHash('sha256').update(response).digest('hex'),messageCount:body.messages.length,toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id)};fs.appendFileSync(path.join(logDir,'requests.jsonl'),JSON.stringify(event)+'\\n');res.on('finish',()=>fs.appendFileSync(path.join(logDir,'finish.jsonl'),JSON.stringify({serial,mode,followup,at:Date.now(),writableFinished:res.writableFinished})+'\\n'));"
assert source.count(old) == 1
source = "import crypto from 'node:crypto';\n" + source.replace(old, new)
server = fixture / 'faux-server.mjs'
server.write_text(source, encoding='utf8')
log = device / 'server'
assert not log.exists()
env = {k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
env.update(C1_R2_PORT=str(port), C1_R2_LOG=str(log))
p = subprocess.Popen(['D:/Programs/nodejs/node.exe', str(server)], env=env, stdout=(device/'server.stdout').open('wb'), stderr=(device/'server.stderr').open('wb'), creationflags=subprocess.CREATE_NO_WINDOW)
(device/'SERVER-START.json').write_text(json.dumps({'serverPid':p.pid,'localPort':port,'serverScript':str(server),'serial':serial,'package':pkg},indent=2),encoding='utf8')
for _ in range(50):
    assert p.poll() is None
    try:
        with socket.create_connection(('127.0.0.1', port), timeout=.2): break
    except OSError: time.sleep(.1)
else: raise RuntimeError('loopback fixture not ready')
probe_source = project / 'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts'
probe = probe_source.read_text().replace('http://127.0.0.1:18765/v1', f'http://127.0.0.1:{port}/v1')
image = project / 'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png'
settings = {'defaultThinkingLevel':'off','defaultProvider':'probe-c1-r2','defaultModel':'c1-r2','packages':['npm:@juicesharp/rpiv-ask-user-question@2.15.0','npm:@juicesharp/rpiv-todo@2.15.0','npm:pi-lens@4.4.8','npm:pi-powerline-footer@0.22.0','npm:pi-subagents@0.84.0','npm:pi-web-access@0.46.0']}
extra = {'extensions':[support+'/probe-fixtures/probe-engine16.ts'], 'env':{'PI_OFFLINE':'1','PI_SKIP_VERSION_CHECK':'1','C1_MULTI_IMAGE':support+'/probe-fixtures/image.png'}}
files = {'files/probe-fixtures/probe-engine16.ts':probe.encode(),'files/probe-fixtures/image.png':image.read_bytes(),'files/pihome/settings.json':json.dumps(settings).encode(),'files/pihome/engine_args.json':json.dumps(extra).encode(),'files/probe-engine16-owner.json':json.dumps({'owner':'leader-direct-closeout-2026-11-06','serial':serial,'apkSha256':install['installedSha256']}).encode()}
written = []
for name, data in files.items():
    echoed = run(['shell','-T','run-as',pkg,'tee',name], data)
    assert echoed == data
    actual = run(['exec-out','run-as',pkg,'cat',name])
    assert actual == data
    written.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
before = run(['reverse','--list']).decode()
assert f'tcp:{port}' not in before
run(['reverse',f'tcp:{port}',f'tcp:{port}'])
record = {'serverPid':p.pid,'localPort':port,'serverScript':str(server),'serverScriptSha256':hashlib.sha256(server.read_bytes()).hexdigest(),'originalServerSha256':hashlib.sha256(original.read_bytes()).hexdigest(),'responseGenerationUnchanged':True,'loggingDifference':'Request/response metadata only, no body or credentials archived','probeSourceSha256':hashlib.sha256(probe_source.read_bytes()).hexdigest(),'files':written,'serial':serial,'package':pkg,'supportPath':support,'priorReverseList':before,'ownedReverse':f'tcp:{port}','scope':'Only newly installed isolated debug package; six fixed package selections plus controlled local fake provider; no real credentials or model calls'}
(device / 'FIXTURE.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps({'ready':True,'serverPid':p.pid,'port':port,'files':len(written)}))
