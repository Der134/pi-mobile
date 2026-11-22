from run import *
s=(ROOT/'a-v2.mjs').read_text(encoding='utf-8').replace("'a-v2'","'a-image'").replace("'a-v2-'","'a-image-'").replace('trial<=5','trial<=1').replace("'a-extension.ts'","'a-image-extension.ts'")
s=s.replace("const env={...process.env,", "const env={...process.env,C1_IMAGE_PATH:path.join(root,'delivery/images/alpha.png'),")
a=s.index(' const runs=');b=s.index(' for(const run of runs)',a);s=s[:a]+" const runs=[{bytes:90*1024,chunk:4096,repeat:trial,mode:'abort-tool'}];\n"+s[b:]
s=s.replace("if(run.mode==='success')assert(result.argsEqual);","if(run.mode==='success'||run.mode==='abort-tool')assert(result.argsEqual);")
(ROOT/'a-image.mjs').write_text(s,encoding='utf-8')
e=(ROOT/'a-extension.ts').read_text(encoding='utf-8');e="import fs from 'node:fs';\n"+e;e=e.replace("content:[{type:'text',text:'C1-PARTIAL 中文'}]", "content:[{type:'text',text:'C1-PARTIAL 中文'},{type:'image',data:fs.readFileSync(process.env.C1_IMAGE_PATH!).toString('base64'),mimeType:'image/png'}]")
(ROOT/'a-image-extension.ts').write_text(e,encoding='utf-8')
