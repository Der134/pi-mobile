import fs from 'node:fs';
import {compile} from '../official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/index.ts';
const D19='https://json-schema.org/draft/2019-09/schema',D20='https://json-schema.org/draft/2020-12/schema';
const cases=[
  ['prefixItems ignored',{prefixItems:[false]},[1],true],
  ['content remains annotation',{contentMediaType:'application/json',contentEncoding:'base64'},'{}',true],
  ['minContains enforced',{contains:{type:'string'},minContains:2},['a'],false],
  ['maxContains enforced',{contains:{type:'string'},maxContains:0},['a'],false],
  ['dependentSchemas enforced',{dependentSchemas:{foo:false}},{foo:1},false],
  ['dependentRequired enforced',{dependentRequired:{foo:['bar']}},{foo:1},false],
  ['unevaluatedProperties enforced',{properties:{foo:true},unevaluatedProperties:false},{foo:1,bar:2},false],
  ['$dynamicRef ignored',{$dynamicRef:'#missing'},1,true],
];
const out=[];
for(const[name,body,input,expected]of cases){const target={$id:'https://review/target',$schema:D19,...body};for(const annotating of [false,true]){try{const schema={$schema:D20,...(annotating?{allOf:[{$ref:'https://review/target'}],unevaluatedProperties:true}:{$ref:'https://review/target'})},v=compile(schema,{schemas:{'https://review/target':target}});const actual=v.check(input),errors=v.errors(input);out.push({name,annotating,expected,actual,errors,pass:actual===expected&&(errors.length===0)===expected});}catch(e){out.push({name,annotating,expected,error:e.message,pass:false});}}}
fs.writeFileSync(new URL('./review-2019.json',import.meta.url),JSON.stringify(out,null,2));console.log(JSON.stringify(out,null,2));
