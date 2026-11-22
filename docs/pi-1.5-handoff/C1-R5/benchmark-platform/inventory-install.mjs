import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
const source=process.argv[2],out=process.argv[3];
const lockBytes=fs.readFileSync(path.join(source,'package-lock.json'));
const lock=JSON.parse(lockBytes),packages=[];
for(const entry of fs.readdirSync(path.join(source,'node_modules'),{withFileTypes:true})){
  if(entry.name.startsWith('.'))continue;
  const names=entry.name.startsWith('@')?fs.readdirSync(path.join(source,'node_modules',entry.name)).map(x=>entry.name+'/'+x):[entry.name];
  for(const name of names){
    const file=path.join(source,'node_modules',name,'package.json');
    if(!fs.existsSync(file))continue;
    const bytes=fs.readFileSync(file),pkg=JSON.parse(bytes),key='node_modules/'+name;
    const locked=lock.packages[key];
    const version=locked?.link?lock.packages[locked.resolved].version:locked?.version;
    if(version!==pkg.version)throw Error('lock mismatch '+name);
    packages.push({name:pkg.name,version:pkg.version,path:key,workspaceLink:!!locked.link,resolved:locked.resolved,integrity:locked.integrity,packageJsonSha256:crypto.createHash('sha256').update(bytes).digest('hex')});
  }
}
fs.writeFileSync(out,JSON.stringify({sourceLockSha256:crypto.createHash('sha256').update(lockBytes).digest('hex'),count:packages.length,allVersionsMatchLock:true,packages},null,2));
