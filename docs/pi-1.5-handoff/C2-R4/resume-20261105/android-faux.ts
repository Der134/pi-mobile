import fs from "node:fs";
import {createFauxCore,fauxAssistantMessage,fauxToolCall} from "@earendil-works/pi-ai";
const prefix="/data/user/0/com.pipocket.pipoc.debug/files/c2r4-lens";
const output=prefix+"/events.jsonl";
const log=(type,data)=>fs.appendFileSync(output,JSON.stringify({type,data})+"\n");
const tools=['ast_grep_search','ast_grep_replace','ast_grep_outline','lsp_navigation','lens_diagnostic_mark'];
const steps=[
 {toolCall:{name:'pi_lens_activate_tools',arguments:{tools}}},
 {toolCall:{name:'ast_grep_outline',arguments:{paths:['sample.ts'],items:'structure',view:'signatures'}}},
 {toolCall:{name:'ast_grep_search',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)'}}},
 {toolCall:{name:'read_symbol',arguments:{symbol:'alpha',path:'sample.ts'}}},
 {toolCall:{name:'read_enclosing',arguments:{path:'sample.ts',line:2}}},
 {toolCall:{name:'symbol_search',arguments:{query:'alpha',lang:'typescript'}}},
 {toolCall:{name:'module_report',arguments:{path:'sample.ts'}}},
 {toolCall:{name:'project_report',arguments:{view:'compact'}}},
 {toolCall:{name:'effective_config',arguments:{}}},
 {toolCall:{name:'lens_diagnostics',arguments:{paths:['sample.ts'],mode:'full'}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'definition',path:'sample.ts',line:3,character:15}}},
 {toolCall:{name:'lsp_navigation',arguments:{operation:'references',path:'sample.ts',line:1,character:17}}},
 {toolCall:{name:'ast_grep_replace',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)',rewrite:'alphaRenamed($$$ARGS)',apply:false}}},
 {toolCall:{name:'ast_grep_replace',arguments:{lang:'typescript',paths:['sample.ts'],pattern:'alpha($$$ARGS)',rewrite:'alphaRenamed($$$ARGS)',apply:true}}},
 {text:'C2 Android faux probe complete.'}
];
export default function(pi:any) {
 process.env.PI_LENS_DISABLE_TOOL_INSTALL="1";
 const faux=createFauxCore({provider:"w1faux",api:"w1faux",models:[{id:"w1-model",name:"W1 Faux"}],tokensPerSecond:100000});
 faux.setResponses(steps.map(s=>s.toolCall?fauxAssistantMessage([fauxToolCall(s.toolCall.name,s.toolCall.arguments)],{stopReason:"toolUse"}):fauxAssistantMessage(s.text??"done")));
 pi.registerProvider("w1faux",{name:"W1 Faux",baseUrl:"http://127.0.0.1:0",apiKey:"w1-dummy",api:faux.api,models:faux.models.map((m:any)=>({id:m.id,name:m.name,api:faux.api,reasoning:false,input:["text"],cost:m.cost,contextWindow:m.contextWindow,maxTokens:m.maxTokens})),streamSimple:faux.streamSimple});
 pi.on("tool_result",async(event:any)=>{log("tool_result",event)});
 pi.on("agent_end",async(event:any)=>{log("agent_end",{messages:event.messages?.length,sample:fs.readFileSync('/data/user/0/com.pipocket.pipoc.debug/files/sample.ts','utf8')})});
 pi.on("session_start",async(_event:any,ctx:any)=>{
  log("session_start",{cwd:ctx.cwd, trusted:ctx.isProjectTrusted()});
  setTimeout(async()=>{
   try {
    const model=ctx.modelRegistry.find("w1faux","w1-model");
    if(!model||model.provider!=="w1faux"||model.id!=="w1-model"){log("blocked","faux model unavailable");return}
    const ok=await pi.setModel(model);
    log("model_selected",{ok,provider:model.provider,id:model.id});
    if(ok!==true){log("blocked","faux model not selected");return}
    pi.sendUserMessage("Run the isolated C2 lens checks.");
   } catch(e) {log("error",String(e))}
  },6000);
 });
}
