import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/schema-runtime');fs.mkdirSync(out,{recursive:true});
const {createJiti}=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/jiti/lib/jiti.mjs')));
const jiti=createJiti(path.join(root,'types/entry.mjs'),{moduleCache:true});
await jiti.import(path.join(root,'types/validation-probes.ts'));
const {result}=await import(pathToFileURL(path.join(root,'types/assert-runner.mjs')));
const cases=result();fs.writeFileSync(path.join(out,'result.json'),JSON.stringify({source:'upstream/packages/ai/test/validation-probes.test.ts',adapter:'types/validation-probes.ts',cases},null,2));
console.log(JSON.stringify({total:cases.length,failed:cases.filter(c=>!c.pass)}));if(!cases.length||cases.some(c=>!c.pass))process.exitCode=1;
