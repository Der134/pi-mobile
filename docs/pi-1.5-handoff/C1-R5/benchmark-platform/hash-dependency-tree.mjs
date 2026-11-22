import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const root=process.argv[2],out=process.argv[3],rows=[];
function visit(dir){
  for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
    const file=path.join(dir,entry.name),relative=path.relative(root,file).split(path.sep).join('/');
    if(entry.isSymbolicLink()){rows.push({path:relative,link:fs.readlinkSync(file)});continue;}
    if(entry.isDirectory())visit(file);
    else if(entry.isFile()){const data=fs.readFileSync(file);rows.push({path:relative,bytes:data.length,sha256:crypto.createHash('sha256').update(data).digest('hex')});}
  }
}
visit(root);rows.sort((a,b)=>a.path.localeCompare(b.path));
fs.writeFileSync(out,JSON.stringify({root,count:rows.length,files:rows.filter(x=>x.sha256).length,rows},null,2));
