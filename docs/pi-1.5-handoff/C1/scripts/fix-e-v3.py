from run import *
s=(ROOT/'e-independent-v2.mjs').read_text(encoding='utf-8').replace("'e-independent-v2'","'e-independent-v3'").replace("req.resolve('@earendil-works/pi-agent-core')", "path.join(base,'node_modules/@earendil-works/pi-agent-core/dist/index.js')");(ROOT/'e-independent-v3.mjs').write_text(s,encoding='utf-8')
