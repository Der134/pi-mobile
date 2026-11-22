// Inspect existing VM objects only. Allowed RPCs: getVM, getIsolate, getObject.
const fs=require('node:fs');
const uri=new URL(process.argv[2]);
const output=process.argv[3];
const expectedPid=Number(process.argv[4]);
if (!output || !Number.isInteger(expectedPid) || expectedPid<=0) throw new Error('Usage: node read-vm-objects.cjs <existing-VM-URI> <new-output.json> <expected-App-PID>');
if (fs.existsSync(output)) throw new Error('Use a new evidence filename; previous failures must remain');
uri.pathname=uri.pathname.replace(/\/+$/,'');
if (!uri.pathname.endsWith('/ws')) uri.pathname+='/ws';
uri.protocol=['https:','wss:'].includes(uri.protocol)?'wss:':'ws:';
const ws=new WebSocket(uri);
const journal=[];
const pending=new Map();
let sequence=0;
ws.addEventListener('message',({data})=>{
  const frame=JSON.parse(String(data));
  if (frame.id==null) return;
  journal.push({direction:'response',frame});
  const waiter=pending.get(String(frame.id));
  if (!waiter) return;
  pending.delete(String(frame.id));clearTimeout(waiter.timer);
  frame.error?waiter.reject(new Error(JSON.stringify(frame.error))):waiter.resolve(frame.result);
});
function rpc(method,params={}) {
  if (!['getVM','getIsolate','getObject'].includes(method)) throw new Error('Only object-read RPCs are allowed');
  const id=String(++sequence),frame={jsonrpc:'2.0',id,method,params};
  journal.push({direction:'request',frame});
  return new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{pending.delete(id);reject(new Error(`timeout: ${method}`));},15000);
    pending.set(id,{resolve,reject,timer});ws.send(JSON.stringify(frame));
  });
}
(async()=>{
  await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>reject(new Error('VM WebSocket open timeout')),15000);
    ws.addEventListener('open',()=>{clearTimeout(timer);resolve();},{once:true});
    ws.addEventListener('error',e=>{clearTimeout(timer);reject(new Error(e.message||'VM WebSocket error'));},{once:true});
  });
  const vm=await rpc('getVM');
  if (Number(vm.pid)!==expectedPid) throw new Error(`VM PID mismatch: expected ${expectedPid}, observed ${vm.pid}`);
  let target;
  for (const ref of vm.isolates??[]) {
    const isolate=await rpc('getIsolate',{isolateId:ref.id});
    const library=isolate.libraries?.find(x=>x.uri==='package:pipocket/engine_service.dart');
    if (library) {target={isolate,library};break;}
  }
  if (!target) throw new Error('EngineService library absent: UNKNOWN');
  const isolateId=target.isolate.id;
  async function object(ref,extra={}) {
    if (!ref?.id || ref.type==='Sentinel') throw new Error(`Unavailable object reference: ${JSON.stringify(ref)}`);
    const value=await rpc('getObject',{isolateId,objectId:ref.id,...extra});
    if (value.type==='Sentinel') throw new Error(`Object unavailable/collected: ${JSON.stringify(value)}`);
    return value;
  }
  const library=await object(target.library);
  const classRef=library.classes?.find(x=>x.name==='EngineService');
  if (!classRef) throw new Error('EngineService class absent: UNKNOWN');
  const klass=await object(classRef);
  const instanceField=klass.fields?.find(x=>x.name==='instance');
  if (!instanceField) throw new Error('Existing static instance field absent: UNKNOWN');
  const field=await object(instanceField);
  if (field.static!==true || !field.staticValue?.id) throw new Error(`Static instance not initialized/readable: ${JSON.stringify(field)}`);
  function bound(instance,name) {return instance.fields?.find(x=>(x.decl?.name??x.name)===name)?.value;}
  async function version(instance) {
    const notifier=await object(bound(instance,'commandsVersion'));
    const value=bound(notifier,'_value');
    if (value?.kind!=='Int' || !Number.isSafeInteger(Number(value.valueAsString))) throw new Error('commandsVersion raw _value unavailable: UNKNOWN');
    return {notifierHash:notifier.identityHashCode,value:Number(value.valueAsString)};
  }
  const beforeVersion=await version(await object(field.staticValue));
  const service=await object(field.staticValue);
  const cacheField=service.fields?.find(x=>(x.decl?.name??x.name)==='piCommands');
  if (!cacheField) throw new Error('piCommands field absent: UNKNOWN');
  const decoded=new Map();
  async function decode(ref) {
    if (!ref || ref.type==='Sentinel') throw new Error(`Unreadable cached value: ${JSON.stringify(ref)}`);
    if (ref.kind==='Null') return null;
    if (ref.kind==='Bool') return ref.valueAsString==='true';
    if (ref.kind==='Int'||ref.kind==='Double') return Number(ref.valueAsString);
    if (ref.kind==='String' && !ref.valueAsStringIsTruncated && typeof ref.valueAsString==='string') return ref.valueAsString;
    if (decoded.has(ref.id)) return decoded.get(ref.id);
    const value=await object(ref,{offset:0,count:1024});
    if (value.kind==='String') {
      const total=value.length;
      if (!Number.isInteger(total)) throw new Error('String length unavailable: UNKNOWN');
      let text=value.valueAsString??'';
      if (value.valueAsStringIsTruncated || text.length!==total) {
        text='';
        while (text.length<total) {
          const part=await object(ref,{offset:text.length,count:Math.min(1024,total-text.length)});
          if (part.kind!=='String'||typeof part.valueAsString!=='string'||!part.valueAsString.length) throw new Error('Incomplete String: UNKNOWN');
          text+=part.valueAsString;
        }
      }
      if (text.length!==total) throw new Error('String length mismatch');
      decoded.set(ref.id,text);return text;
    }
    const list=value.kind==='List',map=value.kind==='Map';
    if (!list&&!map) throw new Error(`Non-JSON cached kind ${value.kind}: UNKNOWN`);
    if (!Number.isInteger(value.length)) throw new Error('Container length unavailable: UNKNOWN');
    const key=list?'elements':'associations';
    const entries=[...(value[key]??[])];
    while (entries.length<value.length) {
      const part=await object(ref,{offset:entries.length,count:Math.min(1024,value.length-entries.length)});
      if (!part[key]?.length) throw new Error('Incomplete container: UNKNOWN');
      entries.push(...part[key]);
    }
    if (entries.length!==value.length) throw new Error('Container length mismatch');
    const result=list?[]:{};
    decoded.set(ref.id,result);
    for (const entry of entries) {
      if (list) result.push(await decode(entry));
      else {
        const name=await decode(entry.key);
        if (typeof name!=='string') throw new Error('Command map key is not String');
        Object.defineProperty(result,name,{value:await decode(entry.value),enumerable:true});
      }
    }
    return result;
  }
  const commands=await decode(cacheField.value);
  if (!Array.isArray(commands)) throw new Error('piCommands is not List: UNKNOWN');
  const again=await object(field.staticValue);
  const after=bound(again,'piCommands');
  const afterVersion=await version(again);
  decoded.clear(); // A second traversal must actually reread containers, even if an ID repeats.
  const commandsAfter=await decode(after);
  const finalVersion=await version(await object(field.staticValue));
  const stability={beforeVersion,afterVersion,finalVersion,
    beforeCache:{referenceId:cacheField.value.id,identityHashCode:cacheField.value.identityHashCode,length:cacheField.value.length},
    afterCache:{referenceId:after?.id,identityHashCode:after?.identityHashCode,length:after?.length},
    sameVersion:beforeVersion.value===afterVersion.value && beforeVersion.value===finalVersion.value,
    sameNotifierHash:beforeVersion.notifierHash===afterVersion.notifierHash && beforeVersion.notifierHash===finalVersion.notifierHash,
    sameLength:Array.isArray(commandsAfter) && commands.length===commandsAfter.length,
    sameContents:JSON.stringify(commands)===JSON.stringify(commandsAfter),
    cacheHashAvailable:Boolean(cacheField.value.identityHashCode && after?.identityHashCode)};
  if (!stability.sameVersion || !stability.sameNotifierHash || !stability.sameLength || !stability.sameContents
      || (stability.cacheHashAvailable && cacheField.value.identityHashCode!==after.identityHashCode)) {
    throw new Error(`Cache changed during bounded object read: UNKNOWN ${JSON.stringify(stability)}`);
  }
  fs.writeFileSync(output,JSON.stringify({classification:'FACT',scope:'existing piCommands VM object traversal only',
    vm:{pid:vm.pid,version:vm.version},expectedAppPid:expectedPid,isolate:target.isolate.id,library:target.library,
    objectIdentity:{class:classRef.id,staticField:instanceField.id,instance:field.staticValue.id,piCommands:cacheField.value.id},
    commands,stability,journal},null,2),{flag:'wx'});
  console.log(JSON.stringify({pid:vm.pid,commandCount:commands.length,rpcs:sequence,methods:['getVM','getIsolate','getObject']}));
})().catch(error=>{
  fs.writeFileSync(output,JSON.stringify({classification:'UNKNOWN',expectedAppPid:expectedPid,error:String(error),stack:error.stack,journal},null,2),{flag:'wx'});
  process.exitCode=1;
}).finally(()=>ws.close());
