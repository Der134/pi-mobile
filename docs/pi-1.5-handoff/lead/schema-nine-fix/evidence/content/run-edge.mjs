import fs from 'node:fs';import assert from 'node:assert/strict';import {compile} from './src/index.ts';
const oldBuffer=globalThis.Buffer,oldEval=globalThis.eval,oldFunction=globalThis.Function;
globalThis.Buffer=undefined;globalThis.eval=()=>{throw new Error('eval forbidden')};globalThis.Function=()=>{throw new Error('Function forbidden')};
const tests=[],check=(name,schema,value,valid,keyword,path='')=>{const v=compile(schema,{draft:'7'}),actual=v.check(value),errors=v.errors(value);assert.equal(actual,valid,name);assert.equal(errors.length===0,valid,name);if(keyword)assert(errors.some(e=>e.keyword===keyword&&e.path===path),name);tests.push({name,actual,errors});};
try {
const content={contentEncoding:'base64',contentMediaType:'application/json'};
const encode=s=>btoa(Array.from(new TextEncoder().encode(s),b=>String.fromCharCode(b)).join(''));
check('UTF8 JSON',content,encode(JSON.stringify({text:'中文😀'})),true);
for(const x of ['%','Zg=','Zg===','A===','Z g==','{}'])check('invalid base64 '+x,content,x,false,'contentEncoding');
check('valid binary non UTF8',{contentEncoding:'base64'},'/w==',true);
check('invalid UTF8 JSON',content,'/w==',false,'contentMediaType');
check('invalid encoded JSON',content,'ezp9Cg==',false,'contentMediaType');
check('empty base64',{contentEncoding:'base64'},'',true);
check('empty JSON',content,'',false,'contentMediaType');
check('JSON scalar',{contentMediaType:'application/json'},'42',true);
check('non string',content,100,true);
check('nested',{properties:{payload:{contentMediaType:'application/json'}}},{payload:'{:}'},false,'contentMediaType','/payload');
check('const branch',{anyOf:[{const:'{:}',contentMediaType:'application/json'},{const:'good'}]},'{:}',false,'contentMediaType');
const v=compile(content,{draft:'2020-12'});assert(v.check('{}'));assert.deepEqual(v.errors('{}'),[]);tests.push({name:'2020 annotation',actual:true,errors:[]});
} finally {globalThis.Buffer=oldBuffer;globalThis.eval=oldEval;globalThis.Function=oldFunction;}
fs.writeFileSync(new URL('./edge-results.json',import.meta.url),JSON.stringify({count:tests.length,node:process.version,bufferDisabled:true,evalDisabled:true,tests},null,2));console.log('edge tests '+tests.length);
