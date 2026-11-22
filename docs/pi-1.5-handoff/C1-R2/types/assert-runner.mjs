import assert from 'node:assert/strict';
import fs from 'node:fs';
const cases=[];let group='';
export function describe(n,fn){const old=group;group=n;fn();group=old;}
export function it(n,fn){try{fn();cases.push({group,name:n,pass:true});}catch(e){cases.push({group,name:n,pass:false,error:String(e)});}}
export function expect(value){return {toBe(expected){assert.equal(value,expected);}};}
export function result(){return cases;}
