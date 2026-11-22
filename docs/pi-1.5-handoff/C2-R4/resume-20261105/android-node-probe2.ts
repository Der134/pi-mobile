import fs from 'node:fs';
import {spawn,spawnSync} from 'node:child_process';
const base='/data/user/0/com.pipocket.pipoc.debug/files';
const output=base+'/c2r4-lens/node-probe2.jsonl';
function log(type:any,data:any){fs.appendFileSync(output,JSON.stringify({type,data})+'\n')}
export default function(pi:any){
 pi.on('session_start',async(_event:any,ctx:any)=>{
  log('environment',{cwd:ctx.cwd,platform:process.platform,execPath:process.execPath,path:process.env.PATH,ld:process.env.LD_LIBRARY_PATH});
  const cli=base+'/bin/ast-grep';
  for(const [name,command] of [['path','ast-grep'],['link',cli],['target',fs.realpathSync(cli)]]){
   const p=spawnSync(command,['--version'],{encoding:'utf8',timeout:30000});
   log('cli-'+name,{command,status:p.status,signal:p.signal,error:p.error?.message,stdout:p.stdout,stderr:p.stderr});
  }
  const root=base+'/c2r4-lsp-retry';
  const child=spawn(process.execPath,[root+'/lsp_probe2.cjs',root+'/typescript-language-server',root+'/typescript',root+'/probe-app2'],{cwd:root,env:process.env});
  let stdout='',stderr='';
  child.stdout.on('data',b=>stdout+=b); child.stderr.on('data',b=>stderr+=b);
  child.on('error',e=>log('lsp-error',String(e)));
  child.on('close',(code,signal)=>{
   log('lsp-close',{code,signal,stdout,stderr});
   try{log('lsp-result',JSON.parse(fs.readFileSync(root+'/probe-app2/result.json','utf8')))}catch(e){log('lsp-result-error',String(e))}
  });
 });
}