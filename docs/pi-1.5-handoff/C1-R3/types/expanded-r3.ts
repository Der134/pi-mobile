import {Type, type Static as BoxStatic} from 'typebox';
import {str,num,int,bool,nul,unknown,lit,oneOf,obj,opt,arr,tuple,map,union,nullable,bytes,compile,type Static} from '@earendil-works/pi-schema';
import type {AgentTool,AgentToolParams} from '@earendil-works/pi-agent-core';
type Equal<A,B>=(<T>()=>T extends A?1:2) extends (<T>()=>T extends B?1:2)?true:false;
type Assert<T extends true>=T;
const boxes=[Type.String(),Type.Number(),Type.Integer(),Type.Boolean(),Type.Null(),Type.Literal('x'),Type.Array(Type.String()),Type.Object({a:Type.String(),b:Type.Optional(Type.Number()),c:Type.Readonly(Type.Boolean()),d:Type.Readonly(Type.Optional(Type.String()))}),Type.Union([Type.String(),Type.Number()]),Type.Record(Type.String(),Type.Number()),Type.Record(Type.Integer(),Type.String()),Type.Unsafe<{v:'typed'}>({}),Type.Unknown(),Type.Any()] as const;
type A0=Assert<Equal<Static<typeof boxes[0]>,BoxStatic<typeof boxes[0]>>>;
type A1=Assert<Equal<Static<typeof boxes[1]>,number>>;
type A2=Assert<Equal<Static<typeof boxes[2]>,number>>;
type A3=Assert<Equal<Static<typeof boxes[3]>,boolean>>;
type A4=Assert<Equal<Static<typeof boxes[4]>,null>>;
type A5=Assert<Equal<Static<typeof boxes[5]>,'x'>>;
type A6=Assert<Equal<Static<typeof boxes[6]>,string[]>>;
type A7=Assert<Equal<Static<typeof boxes[7]>,BoxStatic<typeof boxes[7]>>>;
type A8=Assert<Equal<Static<typeof boxes[8]>,string|number>>;
type A9=Assert<Equal<Static<typeof boxes[9]>,Record<string,number>>>;
type A10=Assert<Equal<Static<typeof boxes[10]>,Record<number,string>>>;
type A11=Assert<Equal<Static<typeof boxes[11]>,{v:'typed'}>>;
type A12=Assert<Equal<Static<typeof boxes[12]>,unknown>>;
type A13=Assert<Equal<Static<typeof boxes[13]>,any>>;
const other=[Type.Enum({a:'x',b:'y'}),Type.Tuple([Type.String()]),Type.Intersect([Type.Object({a:Type.String()}),Type.Object({b:Type.String()})])] as const;
type U0=Assert<Equal<AgentToolParams<typeof other[0]>,unknown>>;
type U1=Assert<Equal<AgentToolParams<typeof other[1]>,unknown>>;
type U2=Assert<Equal<AgentToolParams<typeof other[2]>,unknown>>;
type AnyTool=Assert<Equal<AgentToolParams<any>,any>>;
type Plain=Assert<Equal<AgentToolParams<{type:'object'}>,unknown>>;
const schema=obj({s:str(),n:num(),i:int(),b:bool(),z:nul(),u:unknown(),l:lit('ok'),e:oneOf(['x',2] as const),o:opt(str()),a:arr(bool()),t:tuple([str(),num()]),m:map(int()),union:union([str(),int()]),null:nullable(str()),bytes:bytes()});
type Expected={s:string;n:number;i:number;b:boolean;z:null;u:unknown;l:'ok';e:'x'|2;o?:string;a:boolean[];t:[string,number];m:Record<string,number>;union:string|number;null:string|null;bytes:Uint8Array};
type Builders=Assert<Equal<Static<typeof schema>,Expected>>;
type Parameters=Assert<Equal<AgentToolParams<typeof schema>,Expected>>;
const tool:AgentTool<typeof boxes[7]>={name:'typed',label:'typed',description:'typed',parameters:boxes[7],outputSchema:{type:'object',properties:{ok:{type:'boolean'}}},prepareArguments(args){const input=args as {a:string};return {a:input.a,c:true};},async execute(id,p){const text:string=p.a;return {content:[{type:'text',text}],details:{ok:true}};}};
const readOnly:AgentToolParams<typeof boxes[7]>={a:'a',c:true};
// @ts-expect-error readonly property is protected by the actual declaration.
readOnly.c=false;
// @ts-expect-error required typed fields cannot become unknown or any.
const wrong:AgentToolParams<typeof boxes[7]>={a:1,c:true};
// @ts-expect-error invalid schema builder array member must be rejected.
const wrongArray:Expected['a']=['not boolean'];
const guard=compile(schema);const candidate:unknown={};if(guard.check(candidate)){const b:Uint8Array=candidate.bytes;void b;}
void [tool,readOnly,wrong,wrongArray];
