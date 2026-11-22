import fs from 'node:fs';
import cp from 'node:child_process';
import net from 'node:net';
import tls from 'node:tls';
import {syncBuiltinESMExports} from 'node:module';
const read=fs.readFileSync, write=fs.writeFileSync, append=fs.appendFileSync, exists=fs.existsSync, mkdir=fs.mkdirSync;
const log=value=>append(process.env.PROBE_TRACE,JSON.stringify(value)+'\n');
let injected=false;
fs.mkdirSync=function(file,...args){
 if(process.env.PROBE_RACE_TARGET && String(file)===process.env.PROBE_RACE_TARGET+'.lock' && !injected && !exists(process.env.PROBE_RACE_TARGET)){
  injected=true;
  const child=cp.spawnSync(process.execPath,['-e',process.env.PROBE_APP_HELPER,process.env.PROBE_CLI,process.env.PROBE_RACE_TARGET],{input:JSON.stringify({next:JSON.stringify({probeApp:'preserve-this-field'})})+'\n',encoding:'utf8',env:{...process.env,NODE_OPTIONS:''}});
  log({event:'actual-app-helper-injected-before-pi-lock',exit:child.status,stdout:child.stdout,stderr:child.stderr});
  if(child.status!==0)throw Error('App helper injection failed');
 }
 return mkdir.call(this,file,...args);
};
fs.existsSync=function(file){
 const result=exists.call(this,file);
 if(String(file)===process.env.PROBE_SETTINGS_TARGET && new Error().stack.includes('withLock'))log({event:'actual-settings-withLock-snapshot',exists:result,lockPresent:exists(String(file)+'.lock')});
 return result;
};
fs.writeFileSync=function(file,...args){
 if(String(file)===process.env.PROBE_AUTH_TARGET)log({event:'actual-auth-write',lockPresent:exists(String(file)+'.lock')});
 return write.call(this,file,...args);
};
globalThis.fetch=async()=>{log({event:'NETWORK-DENIED',api:'fetch'});throw Error('Probe forbids external requests');};
const denied=()=>{log({event:'NETWORK-DENIED',api:'socket'});throw Error('Probe forbids sockets');};
net.connect=net.createConnection=tls.connect=denied;
syncBuiltinESMExports();
