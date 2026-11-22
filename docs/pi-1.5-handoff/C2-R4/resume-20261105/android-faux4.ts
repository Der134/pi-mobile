import fs from "node:fs";
import {createFauxCore,fauxAssistantMessage,fauxToolCall} from "@earendil-works/pi-ai";
const root="/data/user/0/com.pipocket.pipoc.debug/files/c2r4-lens";
const sample="/data/user/0/com.pipocket.pipoc.debug/files/c2r4-project/sample.ts";
const log=(type:any,data:any)=>fs.appendFileSync(root+"/events4.jsonl",JSON.stringify({type,data})+"\n");
const call=(name:string,args:any)=>({toolCall:{name,arguments:args}});
const steps=[
 call("pi_lens_activate_tools",{tools:["ast_grep_search","ast_grep_replace","ast_grep_outline","lsp_navigation","lens_diagnostic_mark"]}),
 call("lsp_navigation",{operation:"definition",path:"sample.ts",line:3,character:15}),
 call("lens_diagnostics",{paths:["sample.ts"],mode:"full"}),
 call("lens_diagnostics",{paths:["sample.ts"],mode:"full"}),
 call("lens_diagnostics",{paths:["sample.ts"],mode:"full"}),
 call("ast_grep_search",{lang:"typescript",paths:["sample.ts"],pattern:"alpha($$$ARGS)"}),
 call("read_symbol",{symbol:"alpha",path:"sample.ts"}),
 call("read_enclosing",{path:"sample.ts",line:2}),
 call("symbol_search",{query:"alpha",lang:"typescript"}),
 call("module_report",{path:"sample.ts"}),
 call("project_report",{view:"compact"}),
 call("ast_grep_outline",{paths:["sample.ts"],items:"structure",view:"signatures"}),
 call("ast_grep_replace",{lang:"typescript",paths:["sample.ts"],pattern:"alpha($$$ARGS)",rewrite:"alphaRenamed($$$ARGS)",apply:false}),
 call("ast_grep_replace",{lang:"typescript",paths:["sample.ts"],pattern:"alpha($$$ARGS)",rewrite:"alphaRenamed($$$ARGS)",apply:true}),
 call("effective_config",{}),
 {text:"C2 Android comprehensive probe phase one complete."}
];
export default function(pi:any){
 process.env.PI_LENS_DISABLE_TOOL_INSTALL="1";
 const faux=createFauxCore({provider:"w1faux",api:"w1faux",models:[{id:"w1-model",name:"W1 Faux"}],tokensPerSecond:100000});
 const convert=(a:any[])=>a.map(s=>s.toolCall?fauxAssistantMessage([fauxToolCall(s.toolCall.name,s.toolCall.arguments)],{stopReason:"toolUse"}):fauxAssistantMessage(s.text??"done"));
 faux.setResponses(convert(steps));
 pi.registerProvider("w1faux",{name:"W1 Faux",baseUrl:"http://127.0.0.1:0",apiKey:"w1-dummy",api:faux.api,models:faux.models.map((m:any)=>({id:m.id,name:m.name,api:faux.api,reasoning:false,input:["text"],cost:m.cost,contextWindow:m.contextWindow,maxTokens:m.maxTokens})),streamSimple:faux.streamSimple});
 let diagnostic:any=null,phase=0,initial='',beforeMark='';
 pi.on("tool_result",async(event:any)=>{
  log("tool_result",event);
  if(event.toolName==="lens_diagnostics"){
   const text=event.content?.map((x:any)=>x.text??'').join('\n')??'';
   const line=text.split('\n').find((x:string)=>x.includes('[typescript:2322]'));
   const match=line?.match(/L([0-9]+): (.*)/);
   if(match && event.details?.lspFilesConfirmed>0) diagnostic={path:"sample.ts",line:Number(match[1]),message:match[2].split(' [typescript:2322]')[0].split(' [not in any tsconfig')[0],rule:'2322',tool:'typescript'};
   if(!diagnostic) await new Promise(r=>setTimeout(r,12000));
  }
  if(event.toolName==="ast_grep_replace") log("replace-file",{input:event.input,sample:fs.readFileSync(sample,'utf8')});
  if(event.toolName==="lens_diagnostic_mark") log("mark-file",{input:event.input,sample:fs.readFileSync(sample,'utf8')});
 });
 pi.on("agent_end",async()=>{
  const content=fs.readFileSync(sample,'utf8');
  log("agent_end",{phase,sample:content,diagnostic});
  if(phase===0 && diagnostic){
   phase=1;beforeMark=content;
   faux.setResponses(convert([call("lens_diagnostic_mark",{...diagnostic,disposition:"defer"}),call("lens_diagnostic_mark",{...diagnostic,disposition:"suppress"}),{text:"C2 Android mark phase complete."}]));
   setTimeout(()=>pi.sendUserMessage("Run the isolated diagnostic mark checks."),2000);
  } else {
   if(phase===1){fs.writeFileSync(sample,beforeMark);log("suppress-restore",{restored:fs.readFileSync(sample,'utf8')===beforeMark})}
   fs.writeFileSync(sample,initial);log("fixture-restore",{restored:fs.readFileSync(sample,'utf8')===initial});
  }
 });
 pi.on("session_start",async(_event:any,ctx:any)=>{
  initial=fs.readFileSync(sample,'utf8');log("session_start",{cwd:ctx.cwd,trusted:ctx.isProjectTrusted(),initial});
  setTimeout(async()=>{try{
   const model=ctx.modelRegistry.find("w1faux","w1-model");
   if(!model||model.provider!=="w1faux"||model.id!=="w1-model"){log("blocked","faux unavailable");return}
   const ok=await pi.setModel(model);log("model_selected",{ok,provider:model.provider,id:model.id});
   if(ok===true)pi.sendUserMessage("Run isolated C2 comprehensive checks.");else log("blocked","faux not selected");
  }catch(e){log("error",String(e))}},6000);
 });
}
