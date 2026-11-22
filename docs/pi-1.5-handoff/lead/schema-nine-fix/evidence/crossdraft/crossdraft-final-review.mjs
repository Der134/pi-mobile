import assert from 'node:assert/strict';
import { compile } from './official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5/packages/schema/src/index.ts';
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
test('explicit root 2020 overrides schema7 reference sibling semantics',()=>{
 const v=compile({$schema:D7,$id:'https://cross.test/options/',type:'string',$ref:'ok'},{draft:'2020-12',schemas:{'https://cross.test/options/ok':true}});
 valid(v,1,false); valid(v,'s',true);
});
test('explicit root7 overrides schema2020 reference sibling semantics',()=>{
 const v=compile({$schema:D20,$id:'https://cross.test/inert/',type:'string',$ref:'https://cross.test/options-ok'},{draft:'7',schemas:{'https://cross.test/options-ok':true}});
 valid(v,1,true);
});
test('registered no-id resource switches from7 to2019',()=>{
 const v=compile({$schema:D7,$ref:'https://cross.test/no-id'},{schemas:{'https://cross.test/no-id':{$schema:D19,dependentRequired:{a:['b']}}}});
 valid(v,{a:1},false); valid(v,{a:1,b:2},true);
});
test('registered no-id resource switches from2020 to7',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id'},{schemas:{'https://cross.test/no-id':{$schema:D7,dependentRequired:{a:['b']}}}});
 valid(v,{a:1},true);
});
test('registered no-id resource children inherit7',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id'},{schemas:{'https://cross.test/no-id':{$schema:D7,properties:{x:{dependentRequired:{a:['b']}}}}}});
 valid(v,{x:{a:1}},true);
});
test('registered no-id resource without schema follows explicit root option',()=>{
 const v=compile({$ref:'https://cross.test/no-id'},{draft:'7',schemas:{'https://cross.test/no-id':{dependentRequired:{a:['b']}}}});
 valid(v,{a:1},true);
});
test('child schema declaration without id does not change2020 resource',()=>{
 const v=compile({$schema:D20,properties:{x:{$schema:D7,dependentRequired:{a:['b']}}}});
 valid(v,{x:{a:1}},false);
});
test('child schema declaration without id does not change7 resource',()=>{
 const v=compile({$schema:D7,properties:{x:{$schema:D20,dependentRequired:{a:['b']}}}});
 valid(v,{x:{a:1}},true);
});
test('nested id without schema inherits2019',()=>{
 const v=compile({$schema:D20,$defs:{historic:{$id:'https://cross.test/nesting',$schema:D19,properties:{x:{$id:'inner',prefixItems:[{type:'string'}]}}}},$ref:'https://cross.test/nesting'});
 valid(v,{x:[1]},true);
});
test('meta registered schema switches draft and preserves sibling assertion',()=>{
 const v=compile({$schema:D7,$ref:'https://cross.test/no-id'},{schemas:{'https://cross.test/no-id':{$schema:'https://cross.test/meta',type:'string',$ref:'https://cross.test/yes'},'https://cross.test/meta':{$schema:D20},'https://cross.test/yes':true}});
 valid(v,1,false); valid(v,'s',true);
});
test('2019 dynamicRef ignored rather than resolving missing schema',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id'},{schemas:{'https://cross.test/no-id':{$schema:D19,$dynamicRef:'https://cross.test/missing',dependentRequired:{a:['b']}}}});
 valid(v,{a:1},false); valid(v,{a:1,b:2},true);
});
test('annotation path ignores2019 prefixItems with outer unevaluated',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id',unevaluatedItems:false},{schemas:{'https://cross.test/no-id':{$schema:D19,prefixItems:[{type:'string'}]}}});
 valid(v,[1],false); valid(v,[],true);
});
test('annotation path honors2019 legacy items tuple',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id',unevaluatedItems:false},{schemas:{'https://cross.test/no-id':{$schema:D19,items:[{type:'integer'}]}}});
 valid(v,[1],true); valid(v,[1,2],false); valid(v,['x'],false);
});
test('annotation path preserves7 reference-only semantics',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id',unevaluatedProperties:false},{schemas:{'https://cross.test/no-id':{$schema:D7,$ref:'https://cross.test/yes',type:'string',dependentRequired:{a:['b']}},'https://cross.test/yes':true}});
 valid(v,1,true); valid(v,{},true); valid(v,{a:1},false);
});
test('annotation path retains2019 dependentRequired',()=>{
 const v=compile({$schema:D20,$ref:'https://cross.test/no-id',unevaluatedProperties:true},{schemas:{'https://cross.test/no-id':{$schema:D19,dependentRequired:{a:['b']}}}});
 valid(v,{a:1},false); valid(v,{a:1,b:2},true);
});
process.stdout.write(JSON.stringify(results,null,2)+'\n');
process.exitCode=results.some(x=>!x.ok)?1:0;


