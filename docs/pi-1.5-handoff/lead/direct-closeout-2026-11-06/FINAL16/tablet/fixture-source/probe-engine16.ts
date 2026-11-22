import fs from 'node:fs';
const sleep=(ms:number)=>new Promise(r=>setTimeout(r,ms));
export default function(pi:any){
 pi.registerProvider('probe-c1-r2', {"baseUrl": "http://127.0.0.1:18886/v1", "api": "openai-completions", "apiKey": "C1-R2-FAKE-ONLY", "models": [{"id": "c1-r2", "name": "C1-R2 local faux (zero billing)", "reasoning": false, "input": ["text", "image"], "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0}, "contextWindow": 128000, "maxTokens": 4096}]});

 pi.registerTool({name:'c1_multi',label:'C1 multi',description:'C1-R2 local interleaved result fixture',parameters:{type:'object',properties:{label:{type:'string'},mode:{type:'string'},blob:{type:'string'}},required:['label','mode']},
 async execute(id:string,args:any,signal:AbortSignal,onUpdate:any){
  const image={type:'image',mimeType:'image/png',data:fs.readFileSync(process.env.C1_MULTI_IMAGE ?? (process.env.HOME + '/probe-c1-r2-image.png')).toString('base64')};
  const delay=({A:1200,B:1600,C:2000} as any)[args.label];
  for(let step=1;step<=3;step++){await sleep(delay);if(signal.aborted)throw new Error('C1 abort '+args.label);onUpdate({content:[{type:'text',text:'partial-'+args.label+'-'+step},image],details:{label:args.label,step}});}
  if(args.mode==='abort')await new Promise((resolve,reject)=>{if(signal.aborted)reject(new Error('C1 abort '+args.label));else signal.addEventListener('abort',()=>reject(new Error('C1 abort '+args.label)),{once:true});});
  if(args.mode==='error'&&args.label==='B')throw new Error('C1 error B');
  return {content:[{type:'text',text:'FINAL-'+args.label},image],details:{label:args.label}};
 }});
}
