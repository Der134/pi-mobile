import { Type, StringEnum, type Static, type TSchema } from '@earendil-works/pi-ai';
import type { AgentTool, AgentToolParams } from '@earendil-works/pi-agent-core';
import {createReadTool} from '@earendil-works/pi-coding-agent';
type Equal<A,B>=(<T>()=>T extends A?1:2) extends (<T>()=>T extends B?1:2)?true:false;
type Assert<T extends true>=T;
const schema=Type.Object({path:Type.String(),limit:Type.Optional(Type.Integer()),mode:StringEnum(['one','two'] as const)});
type Value=Static<typeof schema>;
type _Path=Assert<Equal<Value['path'],string>>;
type _Limit=Assert<Equal<Value['limit'],number|undefined>>;
type _Mode=Assert<Equal<Value['mode'],'one'|'two'>>;
const accepted:Value={path:'fixture',mode:'one'};
// @ts-expect-error: a numeric path must be rejected by actual Static.
const rejected:Value={path:12,mode:'one'};
const jsonSchema:TSchema=schema;
const tool:AgentTool<typeof schema>={name:'probe',label:'probe',description:'probe',parameters:schema,async execute(id,params){const path:string=params.path;return {content:[{type:'text',text:path}],details:{}};}};
type _Params=Assert<Equal<AgentToolParams<typeof schema>,Value>>;
const read=createReadTool('.');
type _ReadPath=Assert<Equal<Parameters<typeof read.execute>[1]['path'],string>>;
void [accepted,rejected,jsonSchema,tool,read];
