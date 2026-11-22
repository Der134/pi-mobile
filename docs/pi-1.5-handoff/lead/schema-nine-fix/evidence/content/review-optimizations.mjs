import fs from 'node:fs';
import {compile} from '../official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/index.ts';
const D7='http://json-schema.org/draft-07/schema#',D20='https://json-schema.org/draft/2020-12/schema';
const cases=[
 ['tagged anyOf payload content',{$schema:D7,anyOf:[{type:'object',required:['kind'],properties:{kind:{const:'bad'},payload:{contentMediaType:'application/json'}}},{type:'object',required:['kind'],properties:{kind:{const:'good'}}}]},{kind:'bad',payload:'{:}'},false],
 ['tagged oneOf payload content',{$schema:D7,oneOf:[{type:'object',required:['kind'],properties:{kind:{const:'bad'},payload:{contentMediaType:'application/json'}}},{type:'object',required:['kind'],properties:{kind:{const:'good'}}}]},{kind:'bad',payload:'{:}'},false],
 ['if content test picks invalid then',{$schema:D7,if:{contentMediaType:'application/json'},then:false,else:true},'{}',false],
 ['if content test picks valid else',{$schema:D7,if:{contentMediaType:'application/json'},then:false,else:true},'{:}',true],
 ['draft7 nested resource switches to2020',{$schema:D7,definitions:{later:{$id:'https://review/later',$schema:D20,contentMediaType:'application/json'}},allOf:[{$ref:'https://review/later'}]},'{:}',true],
 ['2020 nested resource switches to draft7',{$schema:D20,$defs:{past:{$id:'https://review/past',$schema:D7,contentMediaType:'application/json'}},$ref:'https://review/past'},'{:}',false],
 ['draft7 nonresource schema marker is inert',{$schema:D7,properties:{payload:{$schema:D20,contentMediaType:'application/json'}}},{payload:'{:}'},false],
 ['2020 nonresource schema marker is inert',{$schema:D20,properties:{payload:{$schema:D7,contentMediaType:'application/json'}}},{payload:'{:}'},true],
];
const out=[];for(const[name,schema,value,expected]of cases){const v=compile(schema),actual=v.check(value),errors=v.errors(value);out.push({name,expected,actual,errors,pass:actual===expected&&(errors.length===0)===expected});}
fs.writeFileSync(new URL('./review-optimizations.json',import.meta.url),JSON.stringify(out,null,2));console.log(JSON.stringify(out,null,2));
