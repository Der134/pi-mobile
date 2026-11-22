import assert from 'node:assert/strict';
const cases=[];let group='';
export function describe(n,fn){const old=group;group=n;fn();group=old;}
export function it(n,fn){cases.push({group,name:n,fn});}
function subset(actual,expected){if(expected&&typeof expected==='object'){for(const k of Object.keys(expected))subset(actual?.[k],expected[k]);}else assert.deepEqual(actual,expected);}
export function expect(v){return {toBe:e=>assert.equal(v,e),toBeUndefined:()=>assert.equal(v,undefined),toEqual:e=>assert.deepEqual(v,e),toMatchObject:e=>subset(v,e),toHaveProperty:k=>assert(Object.hasOwn(v,k)),not:{toHaveProperty:k=>assert(!Object.hasOwn(v,k))}};}
export async function execute(){const result=[];for(const c of cases){try{await c.fn();result.push({group:c.group,name:c.name,pass:true});}catch(e){result.push({group:c.group,name:c.name,pass:false,error:String(e),stack:e.stack});}}return result;}
