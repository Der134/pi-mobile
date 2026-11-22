import fs from 'node:fs';
import path from 'node:path';
import {spawn, spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
const [root, evidence, oldSource, w1Source] = process.argv.slice(2);
const cli=path.join(root,'pi-apk/dist/bundle/cli.js');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const home=path.join(root,'pihome'), cwd=path.join(root,'workspace');
fs.mkdirSync(home,{recursive:true}); fs.mkdirSync(cwd,{recursive:true});
const env={...process.env,PI_CODING_AGENT_DIR:home,PI_OFFLINE:'1'};
for(const k of Object.keys(env)) if(/API_KEY|TOKEN|SECRET|CREDENTIAL/i.test(k)) delete env[k];
env.HOME=home; env.USERPROFILE=home;
const version=spawnSync(process.execPath,[cli,'--version'],{cwd,env,encoding:'utf8'});
fs.writeFileSync(path.join(evidence,'version.json'),JSON.stringify({node:process.version,exit:version.status,stdout:version.stdout,stderr:version.stderr},null,2));
if(version.status!==0||version.stdout.trim()!=='1.5.0') throw Error('version');
async function rpc(label, extra=[], commands=['get_state','get_commands'], sessionPath=null) {
 const child=spawn(process.execPath,[cli,'--mode','rpc','--offline',...(extra.includes('--session')?[]:['--no-session']),...extra],{cwd,env,stdio:['pipe','pipe','pipe']});
 let stdout='',stderr=''; const frames=[];
 child.stdout.on('data',d=>{stdout+=d;}); child.stderr.on('data',d=>{stderr+=d;});
 const exited=new Promise(resolve=>child.once('exit',(code,signal)=>resolve({code,signal})));
 if(sessionPath){
  child.stdin.write(JSON.stringify({id:'switch',type:'switch_session',sessionPath})+'\n');
  const until=Date.now()+30000;
  while(Date.now()<until&&!stdout.includes('"id":"switch"')) await new Promise(r=>setTimeout(r,100));
  const switched=stdout.split(/\r?\n/).filter(Boolean).map(l=>JSON.parse(l)).find(f=>f.id==='switch');
  if(!switched?.success){child.kill();throw Error('switch_session failed '+JSON.stringify(switched));}
 }
 for(const [i,type] of commands.entries()) child.stdin.write(JSON.stringify({id:String(i),type})+'\n');
 const start=Date.now();
 while(Date.now()-start<45000){
  const lines=stdout.trim().split(/\r?\n/).filter(Boolean);
  if(commands.every((_,i)=>lines.some(l=>{try{return JSON.parse(l).id===String(i);}catch{return false;}}))) break;
  await new Promise(r=>setTimeout(r,100));
 }
 child.stdin.end();
 let stop='stdin EOF';
 const sentinel={};
 let result=await Promise.race([exited,new Promise(r=>setTimeout(()=>r(sentinel),3000))]);
 if(result===sentinel){stop='SIGTERM after EOF';child.kill('SIGTERM');result=await exited;}
 fs.writeFileSync(path.join(evidence,label+'.stdout.jsonl'),stdout);
 fs.writeFileSync(path.join(evidence,label+'.stderr'),stderr);
 for(const l of stdout.trim().split(/\r?\n/).filter(Boolean)) frames.push(JSON.parse(l));
 const responses=commands.map((type,i)=>{const f=frames.find(f=>f.id===String(i));if(!f||f.success!==true) throw Error(label+': '+type+' failed');return {type,success:f.success};});
 fs.writeFileSync(path.join(evidence,label+'.json'),JSON.stringify({responses,stop,exit:result,pid:child.pid,frames:frames.length},null,2));
 return frames;
}
await rpc('rpc-clean');
const old=path.join(root,'old-copy.jsonl'); fs.copyFileSync(oldSource,old);
const originalCopyHash=hash(old);
const oldLines=fs.readFileSync(old,'utf8').split(/\r?\n/);
const normalizedHeader=JSON.parse(oldLines[0]); normalizedHeader.cwd=cwd;
oldLines[0]=JSON.stringify(normalizedHeader); fs.writeFileSync(old,oldLines.join('\n'));
const before=hash(old);
const oldFrames=await rpc('rpc-old-session',[],['get_state','get_commands','get_messages','get_session_stats'],old);
const oldHeader=JSON.parse(fs.readFileSync(oldSource,'utf8').split(/\r?\n/)[0]);
if(oldFrames.find(f=>f.id==='0').data.sessionId!==oldHeader.id || oldFrames.find(f=>f.id==='2').data.messages.length===0) throw Error('old session not actually loaded');
fs.writeFileSync(path.join(evidence,'old-session.json'),JSON.stringify({source:oldSource,sourceHash:hash(oldSource),originalCopyHash,normalizedCwd:cwd,copyBefore:before,copyAfter:hash(old),sourceUnchanged:hash(oldSource)===originalCopyHash},null,2));
if(fs.existsSync(w1Source)){
 fs.cpSync(w1Source,path.join(home,'npm'),{recursive:true});
 fs.writeFileSync(path.join(home,'settings.json'),JSON.stringify({packages:['npm:pi-web-access','npm:@juicesharp/rpiv-ask-user-question','npm:@juicesharp/rpiv-todo','npm:pi-lens','npm:pi-powerline-footer','npm:pi-subagents']}));
 await rpc('rpc-w1-load',[],['get_state','get_commands']);
} else fs.writeFileSync(path.join(evidence,'w1-unavailable.txt'),'W1 isolated npm tree unavailable; package load handed to W4.');
console.log('desktop candidate version, clean RPC, old-session copy and W1 load probes completed');
