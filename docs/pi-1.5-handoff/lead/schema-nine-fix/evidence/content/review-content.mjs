import fs from 'node:fs';
import crypto from 'node:crypto';
import {compile} from '../official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/index.ts';
const D7='http://json-schema.org/draft-07/schema#', D20='https://json-schema.org/draft/2020-12/schema';
const cases=[];
function add(name,schema,value,expected,options={}) {const v=compile(schema,options), actual=v.check(value), errors=v.errors(value);cases.push({name,expected,actual,errors,pass:actual===expected && (errors.length===0)===expected});}
const ref7={$id:'https://review/d7-ref',$schema:D7,$ref:'https://review/accept-all',contentMediaType:'application/json'};
const reg={'https://review/d7-ref':ref7,'https://review/accept-all':true};
add('2020 annotating reference to draft7 ref ignores content sibling',{$schema:D20,allOf:[{$ref:'https://review/d7-ref'}],unevaluatedProperties:true},'{:}',true,{schemas:reg});
add('2020 ordinary reference to draft7 ref ignores content sibling',{$schema:D20,$ref:'https://review/d7-ref'},'{:}',true,{schemas:reg});
add('2020 annotating reference to draft7 plain content asserts',{$schema:D20,allOf:[{$ref:'https://review/d7-content'}],unevaluatedProperties:true},'{:}',false,{schemas:{'https://review/d7-content':{$schema:D7,contentMediaType:'application/json'}}});
add('draft7 direct bare content asserts',{$schema:D7,contentMediaType:'application/json'},'{:}',false);
add('draft7 annotated type content asserts',{$schema:D7,type:'string',title:'case',contentMediaType:'application/json'},'{:}',false);
add('draft7 anyOf content const branch asserts',{$schema:D7,anyOf:[{const:'{:}',contentMediaType:'application/json'},{const:'good'}]},'{:}',false);
add('draft7 oneOf content const branch asserts',{$schema:D7,oneOf:[{const:'{:}',contentMediaType:'application/json'},{const:'good'}]},'{:}',false);
add('2020 unevaluated string content remains annotation',{$schema:D20,contentMediaType:'application/json',unevaluatedProperties:false},'{:}',true);
const output={node:process.version,count:cases.length,cases};fs.writeFileSync(new URL(process.argv[2] ?? './review-content-final.json',import.meta.url),JSON.stringify(output,null,2));console.log(JSON.stringify(output,null,2));
