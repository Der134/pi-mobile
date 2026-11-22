import fs from 'node:fs';import path from 'node:path';import crypto from 'node:crypto';import assert from 'node:assert/strict';import {pathToFileURL} from 'node:url';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/mcp-cli-r3');assert(!fs.existsSync(out));fs.mkdirSync(out);const dir=path.join(root,'runtime/mcp-cli-r3'),agent=path.join(dir,'agent'),cwd=path.join(dir,'cwd');fs.mkdirSync(agent,{recursive:true});fs.mkdirSync(path.join(cwd,'.pi'),{recursive:true});process.env.PI_CODING_AGENT_DIR=agent;
const load=p=>import(pathToFileURL(path.join(root,'engine150/pi-apk',p))),save=(n,x)=>fs.writeFileSync(path.join(out,n+'.json'),JSON.stringify(x,null,2)),sha=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
globalThis.fetch=()=>{throw new Error('Network forbidden in CLI argument test');};
const globalFile=path.join(agent,'mcp.json'),projectFile=path.join(cwd,'.pi/mcp.json');fs.writeFileSync(globalFile,'\ufeff'+JSON.stringify({mcpServers:{global:{url:'http://127.0.0.1:1/mcp'},gurker:{command:process.execPath,args:['--version']}},custom:'keep'}));fs.writeFileSync(projectFile,'\ufeff'+JSON.stringify({mcpServers:{local:{command:process.execPath,args:['--version']},localhttp:{url:'http://127.0.0.1:1/mcp'}}}));const projectHash=sha(projectFile);
const {ProjectTrustStore}=await load('dist/core/trust-manager.js');const trust=new ProjectTrustStore(agent);trust.set(cwd,true);const lower=cwd[0].toLowerCase()+cwd.slice(1);assert.equal(trust.get(lower),true);save('drive-trust',{cwd,alternate:lower,stored:trust.get(cwd),alternateResult:trust.get(lower)});
const {runMcpCommand}=await load('dist/extensions/mcp/cli.js');const results=[];let opens=0;
for(const spec of [
 {args:['login','global','-l'],exit:1,match:'not in the project'},
 {args:['logout','global','-l'],exit:1,match:'not in the project'},
 {args:['login','local','-l'],exit:1,match:'does not use OAuth'},
 {args:['logout','localhttp','-l'],exit:0,match:'No stored credentials'},
 {args:['login','gurkr'],exit:1,match:'Did you mean "gurker"'},
 {args:['logout','local','--mispelled'],exit:1,match:'--mispelled'},
 {args:['add','probe-bom','--url','http://127.0.0.1:1/mcp'],exit:0,match:'probe-bom'},
 {args:['remove','probe-bom'],exit:0,match:'probe-bom'}]){
 const before=fs.readFileSync(globalFile),log=[],error=[];const code=await runMcpCommand(spec.args,{cwd,agentDir:agent,openUrl:url=>{opens++;throw new Error('Unexpected OAuth launch '+url)},log:x=>log.push(x),error:x=>error.push(x)});const result={spec,code,log,error,beforeBase64:before.toString('base64'),afterBase64:fs.readFileSync(globalFile).toString('base64'),projectHashAfter:sha(projectFile)};results.push(result);save('cases',results);assert.equal(code,spec.exit);assert([...log,...error].join('\n').includes(spec.match));assert.equal(sha(projectFile),projectHash);
}assert.equal(opens,0);save('summary',{calls:results.length,opens,projectHash,projectHashAfter:sha(projectFile),note:'Local option/config paths only; no external OAuth authorization'});
