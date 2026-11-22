import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
export default function(pi:any) {
 pi.on('session_start',async (_:any,ctx:any)=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'probe-env-'));
  fs.writeFileSync(path.join(dir,'ok'),'ok');
  const record={platform:process.platform,version:process.version,tmpdir:os.tmpdir(),tmpdirEnv:process.env.TMPDIR,content:fs.readFileSync(path.join(dir,'ok'),'utf8')};
  fs.writeFileSync(path.join(process.env.HOME!,'probe-env.json'),JSON.stringify(record));
  fs.rmSync(dir,{recursive:true});
  ctx.ui.setStatus('probe-env',`temp OK: ${record.tmpdir}`);
 });
 pi.registerCommand('probe-dialogs',{description:'Controlled dialog regression',handler:async (_:any,ctx:any)=>{
  const first=ctx.ui.confirm('probe lower expires','lower',{timeout:1500});
  const second=ctx.ui.confirm('probe upper remains','upper');
  const results=await Promise.all([first,second]);
  fs.writeFileSync(path.join(process.env.HOME!,'probe-dialogs.json'),JSON.stringify(results));
 }});
}
