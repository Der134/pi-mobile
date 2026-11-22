// Read an already running debug App VM. No attach, refresh, start or new engine.
const fs = require('node:fs');
const uri = new URL(process.argv[2]);
const output = process.argv[3];
const expectedPid = Number(process.argv[4]);
if (!output || !Number.isInteger(expectedPid) || expectedPid <= 0) throw new Error('Usage: node read-vm-cache.cjs <existing-VM-URI> <new-output.json> <expected-App-PID>');
if (fs.existsSync(output)) throw new Error('Evidence output already exists; choose a new filename');
uri.pathname = uri.pathname.replace(/\/+$/, '');
if (!uri.pathname.endsWith('/ws')) uri.pathname += '/ws';
uri.protocol = ['https:', 'wss:'].includes(uri.protocol) ? 'wss:' : 'ws:';
const ws = new WebSocket(uri);
const journal = [];
const pending = new Map();
let sequence = 0;

ws.addEventListener('message', ({data}) => {
  const frame = JSON.parse(String(data));
  if (frame.id == null) return;
  journal.push({direction:'response',frame});
  const waiter = pending.get(String(frame.id));
  if (!waiter) return;
  pending.delete(String(frame.id));
  clearTimeout(waiter.timer);
  frame.error ? waiter.reject(new Error(JSON.stringify(frame.error))) : waiter.resolve(frame.result);
});

function rpc(method, params={}) {
  const id = String(++sequence);
  const frame = {jsonrpc:'2.0',id,method,params};
  journal.push({direction:'request',frame});
  return new Promise((resolve,reject) => {
    const timer = setTimeout(() => {pending.delete(id);reject(new Error(`timeout: ${method}`));},15000);
    pending.set(id,{resolve,reject,timer});
    ws.send(JSON.stringify(frame));
  });
}

(async () => {
  await new Promise((resolve,reject) => {
    const timeout = setTimeout(() => reject(new Error('VM WebSocket open timeout')),15000);
    ws.addEventListener('open',() => {clearTimeout(timeout);resolve();},{once:true});
    ws.addEventListener('error',event => {clearTimeout(timeout);reject(new Error(event.message || 'VM WebSocket connection error'));},{once:true});
  });
  const vm = await rpc('getVM');
  if (Number(vm.pid) !== expectedPid) throw new Error(`VM PID mismatch: expected ${expectedPid}, observed ${vm.pid}`);
  let target;
  for (const ref of vm.isolates ?? []) {
    const isolate = await rpc('getIsolate',{isolateId:ref.id});
    const library = isolate.libraries?.find(item => item.uri === 'package:pipocket/engine_service.dart');
    if (library) {target={isolate,library};break;}
  }
  if (!target) throw new Error('EngineService library absent: UNKNOWN');
  const isolateId = target.isolate.id;
  const evaluated = await rpc('evaluate',{isolateId,targetId:target.library.id,
    expression:'jsonEncode(EngineService.instance.piCommands)',disableBreakpoints:true});
  if (evaluated.kind !== 'String') throw new Error(`Cache evaluation is not a String: ${JSON.stringify(evaluated)}`);
  let text = evaluated.valueAsString ?? '';
  const total = evaluated.length;
  if (evaluated.valueAsStringIsTruncated || (Number.isInteger(total) && text.length !== total)) {
    if (!evaluated.id || !Number.isInteger(total)) throw new Error('Complete String length unavailable: UNKNOWN');
    text='';
    while (text.length < total) {
      const offset=text.length;
      const part=await rpc('getObject',{isolateId,objectId:evaluated.id,offset,count:Math.min(1024,total-offset)});
      const chunk=part.valueAsString;
      if (part.kind !== 'String' || typeof chunk !== 'string' || !chunk.length || (part.offset ?? 0) !== offset
          || (part.count != null && part.count !== chunk.length)) throw new Error('String incomplete/expired/collected: UNKNOWN');
      text+=chunk;
    }
    if (text.length !== total) throw new Error('String length mismatch');
  }
  const commands=JSON.parse(text);
  if (!Array.isArray(commands)) throw new Error('Cache is not a command list');
  fs.writeFileSync(output,JSON.stringify({classification:'FACT',scope:'existing App cached commands only',
    vm:{pid:vm.pid,version:vm.version},expectedAppPid:expectedPid,isolate:{id:isolateId,name:target.isolate.name},
    library:target.library,stringCodeUnits:text.length,commands,journal},null,2),{flag:'wx'});
  console.log(JSON.stringify({pid:vm.pid,commandCount:commands.length}));
})().catch(error => {
  fs.writeFileSync(output,JSON.stringify({classification:'UNKNOWN',error:String(error),stack:error.stack,
    expectedAppPid:expectedPid,journal},null,2),{flag:'wx'});
  process.exitCode=1;
}).finally(() => ws.close());
