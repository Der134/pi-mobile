from run import *
s=(ROOT/'c-classifier-v3.mjs').read_text(encoding='utf-8').replace("'c-classifier-v3'","'c-classifier-v4'").replace('const photo=r.content.find(x=>x.type==="image");','const photo=r;').replace(".find(e=>e.type==='tool_execution_end')",".find(e=>e.type==='tool_execution_end'&&e.toolName==='codemode')");(ROOT/'c-classifier-v4.mjs').write_text(s,encoding='utf-8')
