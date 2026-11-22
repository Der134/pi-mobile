from run import *
s=(ROOT/'a-v2.mjs').read_text(encoding='utf-8').replace("'a-v2'","'a-fresh'").replace("'a-v2-'","'a-fresh-'")
s=s.replace("for(let trial=1;trial<=5;trial++){", "for(let trial=1;trial<=5;trial++)for(const spec of [90*1024,500*1024].flatMap(bytes=>[1,7,4096].map(chunk=>({bytes,chunk})))){")
s=s.replace("'a-fresh-'+version+'-'+trial", "'a-fresh-'+version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk")
s=s.replace("version+'-'+trial+'.launch'", "version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.launch'").replace("version+'-'+trial+'.stderr'", "version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.stderr'").replace("version+'-'+trial+'.exit'", "version+'-'+trial+'-'+spec.bytes+'-'+spec.chunk+'.exit'")
s=s.replace("const runs=[{bytes:500*1024,chunk:4096,repeat:trial,mode:'success'},{bytes:500*1024,chunk:4096,repeat:trial,mode:'abort-stream'}];", "const runs=[{...spec,repeat:trial,mode:'success'}];")
(ROOT/'a-fresh.mjs').write_text(s,encoding='utf-8')
