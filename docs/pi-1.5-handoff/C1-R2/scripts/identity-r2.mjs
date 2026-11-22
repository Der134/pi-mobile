import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const root=process.env.C1_ROOT,out=path.join(root,'delivery/identity-r2');fs.mkdirSync(out,{recursive:true});
const {createJiti}=await import(pathToFileURL(path.join(root,'engine150/pi-apk/node_modules/jiti/lib/jiti.mjs')));
const jiti=createJiti(path.join(root,'types/entry.mjs'),{moduleCache:true});
const {trace}=await jiti.import(path.join(root,'types/identity.test.ts'));
const {execute}=await import(pathToFileURL(path.join(root,'types/async-assert-runner.mjs')));
const cases=await execute();fs.writeFileSync(path.join(out,'result.json'),JSON.stringify({source:'upstream/packages/ai/test/identity.test.ts',cases,trace},null,2));
console.log(JSON.stringify({total:cases.length,failed:cases.filter(c=>!c.pass)}));if(!cases.length||cases.some(c=>!c.pass))process.exitCode=1;
