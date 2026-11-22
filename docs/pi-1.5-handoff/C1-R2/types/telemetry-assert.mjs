import assert from 'node:assert/strict';
const cases=[];let group='';
export function describe(n,fn){const old=group;group=n;fn();group=old;}
export function it(n,fn){cases.push({group,name:n,fn});}
function subset(actual,expected){if(expected&&typeof expected==='object'){for(const k of Object.keys(expected))subset(actual?.[k],expected[k]);}else assert.deepEqual(actual,expected);}
it.each=(values)=>(n,fn)=>values.forEach(v=>it(n.replace('%s',String(v)),()=>fn(v)));
export const vi={waitFor:async(fn)=>{for(let i=0;i<100;i++){try{return fn();}catch(e){if(i===99)throw e;await new Promise(r=>setTimeout(r,5));}}}};
export function expect(v){return {toContain:e=>assert(v.includes(e)),toMatch:e=>assert(e.test(v)),toHaveLength:e=>assert.equal(v.length,e),toBe:e=>assert.equal(v,e),toBeUndefined:()=>assert.equal(v,undefined),toEqual:e=>assert.deepEqual(v,e),toMatchObject:e=>subset(v,e),toHaveProperty:k=>assert(Object.hasOwn(v,k)),not:{toContain:e=>assert(!v.includes(e)),toMatch:e=>assert(!e.test(v)),toHaveProperty:k=>assert(!Object.hasOwn(v,k))}};}
export async function execute(){const result=[];for(const c of cases){try{await c.fn();result.push({group:c.group,name:c.name,pass:true});}catch(e){result.push({group:c.group,name:c.name,pass:false,error:String(e),stack:e.stack});}}return result;}
