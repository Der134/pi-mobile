import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/custom-format-driver-v2');fs.mkdirSync(out,{recursive:true});
const {createJiti}=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/jiti/lib/jiti.mjs')));
const jiti=createJiti(path.join(root,'types/entry.mjs'),{moduleCache:true});
await jiti.import(path.join(root,'types/custom-format-r2-v2.ts'));console.log('actual paired custom format/void/property/additional cases passed');
