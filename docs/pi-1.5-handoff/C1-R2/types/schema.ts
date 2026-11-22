import {obj,str,int,opt,arr,compile,type Static} from '@earendil-works/pi-schema';
import {Type} from 'typebox';
import type {AgentToolParams} from '@earendil-works/pi-agent-core';
type Equal<A,B>=(<T>()=>T extends A?1:2) extends (<T>()=>T extends B?1:2)?true:false;
type Assert<T extends true>=T;
const schema=obj({path:str(),limit:opt(int()),tags:arr(str())});
type Value=Static<typeof schema>;
type _Path=Assert<Equal<Value['path'],string>>;
type _Limit=Assert<Equal<Value['limit'],number|undefined>>;
const valid:Value={path:'fixed',tags:[]};
// @ts-expect-error: a string cannot be used as tags.
const invalid:Value={path:'fixed',tags:'bad'};
const box=Type.Object({name:Type.String(),count:Type.Optional(Type.Number())});
type Box=Static<typeof box>;
type _Box=Assert<Equal<Box['name'],string>>;
type _Agent=Assert<Equal<AgentToolParams<typeof box>,Box>>;
const unsupported=Type.Tuple([Type.String()]);
type _Unsupported=Assert<Equal<AgentToolParams<typeof unsupported>,unknown>>;
void [valid,invalid,compile(schema)];
