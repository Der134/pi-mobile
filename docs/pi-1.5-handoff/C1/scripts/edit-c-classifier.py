from run import *
s=(ROOT/'c.mjs').read_text(encoding='utf-8').replace("'c-v3'","'c-classifier'")
s=s.replace("const configPath=", "config.mcpServers={};const configPath=")
s=s.replace("credentials:AuthStorage.inMemory()", "credentials:AuthStorage.inMemory({openai:{type:'api_key',key:'C1-FAKE'}})")
s=s.replace("noTools:true", "noTools:false")
s=s.replace("const body=JSON.parse(init.body);const step=", "const body=JSON.parse(init.body);if(String(url).endsWith('/decisions')){const response=JSON.stringify({answers:[{name:'approved',type:'predicate',probability:0.9}],usage:{input_tokens:100,output_tokens:5}});save('classifier-transport',{url:String(url),body,response});return new Response(response,{headers:{'content-type':'application/json'}});}const step=")
a=s.index("await probe('direct'");b=s.index("save('config-preserved'",a)
s=s[:a]+"""const script='const r=await tools.read({path:'+JSON.stringify(path.join(root,'delivery/images/alpha.png'))+'}); const photo=r.content.find(x=>x.type==="image"); const result=await models.classify({provider:"openai",id:"gpt-6-luna"},{state:{text:"yes"},images:[photo],questions:{approved:{type:"bool",instructions:"Does this express approval?",criteria:{true:"Approval",false:"No approval"}}}});text(result);image(photo);';
const probeResult=await probe('codemode-classifier-image',[{name:'codemode',args:{code:script}}]);const end=probeResult.events.find(e=>e.type==='tool_execution_end');assert(end.result.content.some(c=>c.type==='image'));assert(end.result.content.some(c=>c.type==='text'&&c.text.includes('0.9')));
"""+s[b:]
(ROOT/'c-classifier.mjs').write_text(s,encoding='utf-8')
