import fs from 'node:fs';
import path from 'node:path';
import {createFauxCore,fauxAssistantMessage,fauxToolCall} from '@earendil-works/pi-ai';
const root=process.env.C2_MARK_ROOT!;
const sample=path.join(root,'cwd','sample.ts');
const eventFile=path.join(root,'logs','mark-events.jsonl');
const initial=fs.readFileSync(sample,'utf8');
const log=(type:string,data:any)=>fs.appendFileSync(eventFile,JSON.stringify({type,data})+'\n');
const call=(name:string,args:any)=>fauxAssistantMessage([fauxToolCall(name,args)],{stopReason:'toolUse'});
export default function(pi:any){
 const faux=createFauxCore({provider:'w1faux',api:'w1faux',models:[{id:'w1-model',name:'W1 Faux'}],tokensPerSecond:100000});
 faux.setResponses([
  call('pi_lens_activate_tools',{tools:['lsp_navigation','lens_diagnostic_mark']}),
  call('lsp_navigation',{operation:'definition',path:'sample.ts',line:3,character:15}),
  call('lens_diagnostics',{paths:['sample.ts'],mode:'full',waitMs:8000}),
  fauxAssistantMessage('No confirmed diagnostic was found; stop.')
 ]);
 pi.registerProvider('w1faux',{name:'W1 Faux',baseUrl:'http://127.0.0.1:0',apiKey:'w1-dummy',api:faux.api,models:faux.models.map((m:any)=>({id:m.id,name:m.name,api:faux.api,reasoning:false,input:['text'],cost:m.cost,contextWindow:m.contextWindow,maxTokens:m.maxTokens})),streamSimple:faux.streamSimple});
 let submitted=false;
 pi.on('tool_result',async(event:any)=>{
  if(event.toolName==='lens_diagnostics'&&!submitted){
   const content=event.content?.map((x:any)=>x.text??'').join('\n')??'';
   const line=content.split('\n').find((x:string)=>x.includes('[typescript:2322]'));
   const match=line?.match(/L([0-9]+): (.*) \[typescript:2322\]/);
   log('diagnostic-observation',{confirmed:event.details?.lspFilesConfirmed??0,line:line??null});
   if(match && event.details?.lspFilesConfirmed>0){
    const identity={path:'sample.ts',line:Number(match[1]),message:match[2],rule:'2322',tool:'typescript'};
    submitted=true;log('mark-identity',identity);
    faux.setResponses([
      call('lens_diagnostic_mark',{...identity,disposition:'defer'}),
      call('lens_diagnostic_mark',{...identity,disposition:'suppress'}),
      fauxAssistantMessage('Diagnostic mark experiment complete.')
    ]);
   }
  }
  if(event.toolName==='lens_diagnostic_mark')log('mark-result',{event,sample:fs.readFileSync(sample,'utf8')});
 });
 pi.on('agent_end',async()=>{
  const final=fs.readFileSync(sample,'utf8');
  fs.writeFileSync(sample,initial);
  log('fixture-restored',{initial,afterMarks:final,restored:fs.readFileSync(sample,'utf8')===initial,submitted});
 });
}
