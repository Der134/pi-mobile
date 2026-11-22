import assert from 'node:assert/strict';
import { compile } from './crossdraft/src/index.ts';
const D7='http://json-schema.org/draft-07/schema#';
const D19='https://json-schema.org/draft/2019-09/schema';
const D20='https://json-schema.org/draft/2020-12/schema';
const results=[];
function test(name, action) { try { action(); results.push({name,ok:true}); } catch(error) { results.push({name,ok:false,error:String(error)}); } }
function valid(v,data,expected){assert.equal(v.check(data),expected); assert.equal(v.errors(data).length===0,expected);}
test('embedded 2019 inherits to child prefixItems',()=>{
 const v=compile({$schema:D20,$defs:{historic:{$id:'https://cross.test/historic',$schema:D19,type:'array',items:{prefixItems:[{type:'string'}]}}},$ref:'https://cross.test/historic'});
 valid(v,[[1]],true);
});
test('embedded draft7 ignores dependentRequired',()=>{
 const v=compile({$schema:D20,$defs:{historic:{$id:'https://cross.test/seven',$schema:D7,dependentRequired:{foo:['bar']}}},$ref:'https://cross.test/seven'});
 valid(v,{foo:1},true);
});
test('draft7 refers to embedded2019 dependentRequired',()=>{
 const v=compile({$schema:D7,definitions:{historic:{$id:'https://cross.test/nineteen',$schema:D19,dependentRequired:{foo:['bar']}}},allOf:[{$ref:'https://cross.test/nineteen'}]});
 valid(v,{foo:1},false); valid(v,{foo:1,bar:2},true);
});
test('resource draft holds for reference through different bases',()=>{
 const doc={$schema:D19,$id:'https://cross.test/shared',type:'array',prefixItems:[{type:'string'}]};
 const v=compile({$schema:D20,allOf:[{$ref:'https://cross.test/alias'},{$ref:'https://cross.test/shared'}]},{schemas:{'https://cross.test/alias':doc}});
 valid(v,[1],true);
});
test('2019 parse does not coerce ignored prefixItems',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/parse'},{coerce:true,schemas:{'https://cross.test/parse':{$schema:D19,type:'array',prefixItems:[{type:'integer'}]}}});
 assert.deepEqual(v.parse(['1']),{ok:true,value:['1']});
});
test('2019 root coerce ignores prefixItems including optional nulls',()=>{
 const v=compile({$schema:D19,type:'array',prefixItems:[{type:'object',properties:{field:{type:'number'}}}]},{coerce:true});
 assert.deepEqual(v.coerce([{field:null}]),[{field:null}]);
});
test('2019 root coerceTypes ignores prefixItems',()=>{
 const v=compile({$schema:D19,type:'array',prefixItems:[{type:'integer'}]},{coerce:true});
 assert.deepEqual(v.coerce(['1']),['1']);
});
test('shared JS subschema across resource contexts',()=>{
 const common={type:'array',prefixItems:[{type:'string'}]};
 const v=compile({$schema:D20,type:'object',properties:{old:{$id:'https://cross.test/old',$schema:D19,allOf:[common]},modern:{$id:'https://cross.test/modern',$schema:D20,allOf:[common]}}});
 valid(v,{old:[1],modern:['yes']},true); valid(v,{old:[1],modern:[1]},false);
});
process.stdout.write(JSON.stringify(results,null,2)+'\n');
process.exitCode=results.some(x=>!x.ok)?1:0;
