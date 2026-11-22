from run import *
s=(ROOT/'e-independent.mjs').read_text(encoding='utf-8').replace("'e-independent'","'e-independent-v2'");s=s.replace("const alias={", "const alias={'typebox/value':req.resolve('typebox/value'),'typebox/compile':req.resolve('typebox/compile'),'@earendil-works/pi-agent-core':req.resolve('@earendil-works/pi-agent-core'),")
(ROOT/'e-independent-v2.mjs').write_text(s,encoding='utf-8')
