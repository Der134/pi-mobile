import fs from 'node:fs';
import {compile} from '../official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/index.ts';
const D7='http://json-schema.org/draft-07/schema#',D20='https://json-schema.org/draft/2020-12/schema';
const out=[];const cases=[
['draft7 minContains ignored',{contains:{type:'string'},minContains:2},['a']],
['draft7 maxContains ignored',{contains:{type:'string'},maxContains:0},['a']],
['draft7 unevaluatedProperties ignored',{unevaluatedProperties:false},{foo:1}],
['draft7 dependentSchemas ignored',{dependentSchemas:{foo:false}},{foo:1}],
['draft7 prefixItems ignored',{prefixItems:[false]},[1]],
];
for(const[name,body,input]of cases){const target={$id:'https://review/target',$schema:D7,...body};for(const annotating of [false,true]){const schema={$schema:D20,...(annotating?{allOf:[{$ref:'https://review/target'}],unevaluatedProperties:true}:{$ref:'https://review/target'})},v=compile(schema,{schemas:{'https://review/target':target}});out.push({name,annotating,expected:true,actual:v.check(input),errors:v.errors(input)});}}
fs.writeFileSync(new URL(process.argv[2] ?? './review-crossdraft-annotations-final.json',import.meta.url),JSON.stringify(out,null,2));console.log(JSON.stringify(out,null,2));
