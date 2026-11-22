from run import *
s=(ROOT/'q-tools.mjs').read_text(encoding='utf-8').replace("'q-tools-v2'","'q-tools-v3'")
s=s.replace("content:'Run the command'", "content:'W0-REQUEST: Run the command'")
s=s.replace("else if(model.api==='openai-completions')assert.equal(body.messages.find(x=>x.role==='tool').content,'(no tool output)');", """else if(model.api==='openai-completions')assert.equal(body.messages.find(x=>x.role==='tool').content,'(no tool output)');
  else if(model.api==='google-generative-ai')assert.equal(body.contents.flatMap(x=>x.parts).find(x=>x.functionResponse).functionResponse.response.output,'');
  if(['gpt-5.4','gpt-5.5'].includes(id))assert(body.tools.some(t=>t.name==='bash'||t.function?.name==='bash'));""")
s=s.replace("const schema={type:'object',properties:{mode:{const:'fixed'},literal:{type:'object',default:{const:'literal-data'}}},required:['mode']};", "const schema=JSON.parse('{\"type\":\"object\",\"properties\":{\"mode\":{\"const\":\"fixed\"},\"literal\":{\"type\":\"object\",\"default\":{\"const\":\"literal-data\"},\"examples\":[{\"const\":\"example\"}],\"enum\":[{\"const\":\"enum-data\"}]},\"__proto__\":{\"const\":\"proto-value\"}},\"required\":[\"mode\"]}');")
s=s.replace(".properties.mode.enum,['fixed']);", ".properties.mode.enum,['fixed']);const converted=(declaration.parameters??declaration.parametersJsonSchema).properties;assert.deepEqual(converted.literal,schema.properties.literal);assert.deepEqual(converted['__proto__'].enum,['proto-value']);")
(ROOT/'q-tools-v3.mjs').write_text(s,encoding='utf-8')
