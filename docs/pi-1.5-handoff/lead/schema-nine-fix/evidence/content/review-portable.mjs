import vm from 'node:vm';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {stripTypeScriptTypes} from 'node:module';
import {fileURLToPath} from 'node:url';
const source=path.resolve(fileURLToPath(new URL('../official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/',import.meta.url)));
const context=vm.createContext({atob,btoa,TextDecoder,TextEncoder,URL,Buffer:undefined},{codeGeneration:{strings:false,wasm:false}});
const modules=new Map(),hashes={};
function load(filename){let m=modules.get(filename);if(m)return m;const code=fs.readFileSync(filename,'utf8');hashes[path.relative(source,filename)]=crypto.createHash('sha256').update(code).digest('hex');m=new vm.SourceTextModule(stripTypeScriptTypes(code),{context,identifier:filename});modules.set(filename,m);return m;}
const root=load(path.join(source,'index.ts'));await root.link((specifier,owner)=>load(path.resolve(path.dirname(owner.identifier),specifier)));await root.evaluate();context.compile=root.namespace.compile;
const probe=new vm.Script(`
  const results=[];
  let evalBlocked=false,functionBlocked=false;
  try{eval('1')}catch{evalBlocked=true}
  try{Function('return 1')()}catch{functionBlocked=true}
  const content={contentMediaType:'application/json',contentEncoding:'base64'};
  const encode=s=>btoa(Array.from(new TextEncoder().encode(s),b=>String.fromCharCode(b)).join(''));
  const data=[
    ['Unicode JSON',encode(JSON.stringify({text:'中文😀'})),true],
    ['Unicode scalar',encode('"😀"'),true],
    ['UTF8 invalid continuation','eyJ4Ijoi/yJ9',false],
    ['UTF8 overlong','eyJ4IjoiwK8ifQ==',false],
    ['UTF8 truncated','eyJ4Ijoi4iJ9',false],
    ['invalid encoded JSON','ezp9Cg==',false],
    ['valid empty base64 but invalid JSON','',false],
    ['trailing newline','e30=\\n',false],
    ['trailing CRLF','e30=\\r\\n',false],
    ['trailing space','e30= ',false],
    ['leading space',' e30=',false],
  ];
  for(const[name,value,expected]of data){const v=compile(content,{draft:'7'}),actual=v.check(value),errors=v.errors(value);if(actual!==expected||(errors.length===0)!==expected)throw Error(name);results.push({name,expected,actual,errors});}
  const binary=compile({contentEncoding:'base64'},{draft:'7'});if(!binary.check('/w=='))throw Error('binary');
  const later=compile(content,{draft:'2020-12'});if(!later.check('{}'))throw Error('2020 annotation');
  ({evalBlocked,functionBlocked,bufferAbsent:typeof Buffer==='undefined',results})
`);
const result=probe.runInContext(context);if(!result.evalBlocked||!result.functionBlocked||!result.bufferAbsent)throw Error('realm restriction failed');
fs.writeFileSync(new URL('./review-portable.json',import.meta.url),JSON.stringify({node:process.version,environment:'isolated VM Web APIs, not an actual browser',hashes,...result},null,2));console.log('portable',result.results.length,'plus binary and annotation checks');
