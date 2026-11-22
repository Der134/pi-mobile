import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import {stripTypeScriptTypes} from 'node:module';
const r=process.argv[2],kind=process.argv[3],official=path.join(r,'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5'),base=path.join(r,'repro/engine150/pi-apk/node_modules');
const source=path.join(official,'packages',kind==='telemetry'?'ai/test/telemetry.test.ts':'schema/test/coerce.test.ts');let s=fs.readFileSync(source,'utf8');
s=s.replace(/from "vitest"/g,'from '+JSON.stringify(pathToFileURL(path.join(r,'shim.mjs')).href));s=s.replace(/from "(@earendil-works\/[^" ]+|typebox)"/g,(m,n)=>'from '+JSON.stringify(pathToFileURL(path.join(base,n,'dist/index.js')).href));
s=s.replace(/from "\.\.\/src\/([^" ]+)\.ts"/g,(m,n)=>'from '+JSON.stringify(pathToFileURL(path.join(base,'@earendil-works',kind==='telemetry'?'pi-ai':'pi-schema','dist',n+'.js')).href));
s=s.replace('import { collectGarbage } from "./memory-helpers.ts";','async function collectGarbage(){for(let i=0;i<4;i++){await new Promise(r=>setImmediate(r));globalThis.gc()}}');
if(kind!=='telemetry')s=s.replace(pathToFileURL(path.join(base,'typebox/dist/index.js')).href,pathToFileURL(path.join(base,'typebox/build/typebox/index.mjs')).href);
s=stripTypeScriptTypes(s,{mode:'transform'});s+='\nimport {run} from '+JSON.stringify(pathToFileURL(path.join(r,'shim.mjs')).href)+';await run('+JSON.stringify(path.join(r,'evidence',kind+'-official.json'))+');';fs.writeFileSync(path.join(r,kind+'-official.mjs'),s);console.log(source);
