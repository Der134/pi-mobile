import fs from 'node:fs';
export default function(pi:any){
 pi.registerTool({name:'c1_echo',label:'C1 echo',description:'Local streaming protocol fixture',parameters:{type:'object',properties:{content:{type:'string'},wait:{type:'boolean'}},required:['content']},
  async execute(id:string,args:any,signal:AbortSignal,onUpdate:any){
   onUpdate?.({content:[{type:'text',text:'C1-PARTIAL 中文'},{type:'image',data:fs.readFileSync(process.env.C1_IMAGE_PATH!).toString('base64'),mimeType:'image/png'}],details:{bytes:Buffer.byteLength(args.content)}});
   if(args.wait)await new Promise((resolve,reject)=>{if(signal.aborted)return reject(new Error('C1 aborted'));signal.addEventListener('abort',()=>reject(new Error('C1 aborted')),{once:true});});
   return {content:[{type:'text',text:'C1-END '+Buffer.byteLength(args.content)}],details:{bytes:Buffer.byteLength(args.content)}};
  }});
}
