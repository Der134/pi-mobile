import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const [modulePath,target,flag,holdMs]=process.argv.slice(2);
const {FileSettingsStorage}=await import(pathToFileURL(modulePath).href);
new FileSettingsStorage(path.dirname(target),path.dirname(target)).withLock('global',(text)=>{
 const settings=JSON.parse(text); settings.realPiWriter=1;
 fs.writeFileSync(flag,'held');
 Atomics.wait(new Int32Array(new SharedArrayBuffer(4)),0,0,Number(holdMs));
 return JSON.stringify(settings);
});
