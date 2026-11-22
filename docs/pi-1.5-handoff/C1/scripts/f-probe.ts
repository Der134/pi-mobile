import fs from 'node:fs';
export default function(pi:any){pi.on('session_start',(_,ctx)=>{fs.appendFileSync(process.env.C1_TRUST_LOG!,JSON.stringify({trusted:ctx.isProjectTrusted(),cwd:ctx.cwd})+'\n');});}
