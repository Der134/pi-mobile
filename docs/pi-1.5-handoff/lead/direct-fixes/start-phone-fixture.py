from pathlib import Path
import hashlib,json,os,socket,subprocess,time

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'SESSION.json').read_text(encoding='utf8'))['root'])
fixture=work/'phone-fixture';fixture.mkdir()
original=project/'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs'
source=original.read_text(encoding='utf8')
before="fs.appendFileSync(path.join(logDir,'requests.jsonl'),JSON.stringify({serial,mode,followup,url:req.url,body,response,deliberateDisconnect:mode==='interrupt'})+'\\n');"
after="""const event={serial,mode,followup,url:req.url,at:Date.now(),responseBytes:Buffer.byteLength(response),responseSha256:crypto.createHash('sha256').update(response).digest('hex'),messageCount:body.messages.length,toolIds:body.messages.filter(m=>m.role==='tool').map(m=>m.tool_call_id)};fs.appendFileSync(path.join(logDir,'requests.jsonl'),JSON.stringify(event)+'\\n');res.on('finish',()=>fs.appendFileSync(path.join(logDir,'finish.jsonl'),JSON.stringify({serial,mode,followup,at:Date.now(),writableFinished:res.writableFinished})+'\\n'));"""
assert source.count(before)==1
source="import crypto from 'node:crypto';\n"+source.replace(before,after)
server=fixture/'faux-server.mjs';server.write_text(source,encoding='utf8')
port=18876
with socket.socket() as s:s.bind(('127.0.0.1',port))
logs=out/'phone/server'
assert not logs.exists()
stdout=(out/'phone/server.stdout').open('wb');stderr=(out/'phone/server.stderr').open('wb')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(C1_R2_PORT=str(port),C1_R2_LOG=str(logs))
p=subprocess.Popen(['D:/Programs/nodejs/node.exe',str(server)],env=env,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
for _ in range(50):
    if p.poll() is not None:raise RuntimeError('fixture server failed')
    try:
        with socket.create_connection(('127.0.0.1',port),timeout=.2):break
    except OSError:time.sleep(.1)
else:raise RuntimeError('fixture server did not listen')
probe=project/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts'
probe_text=probe.read_text(encoding='utf8').replace('http://127.0.0.1:18765/v1','http://127.0.0.1:18876/v1')
(fixture/'probe-direct-c3.ts').write_text(probe_text,encoding='utf8')
record={'serverPid':p.pid,'localPort':port,'node':'D:/Programs/nodejs/node.exe','serverScript':str(server),'serverScriptSha256':hashlib.sha256(server.read_bytes()).hexdigest(),'originalServerSha256':hashlib.sha256(original.read_bytes()).hexdigest(),'difference':'Only logging: retain request/response metadata and server finish; response generation unchanged. Port selected with existing environment override.','probe':str(fixture/'probe-direct-c3.ts'),'probeDifference':'Only loopback port18765 to18876','image':str(project/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/image.png'),'rawRequestsArchived':False}
(out/'phone/fixture.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps({'serverPid':p.pid,'localPort':port,'ready':True}))
