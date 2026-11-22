from run import *
s=(ROOT/'c-classifier-v2.mjs').read_text(encoding='utf-8').replace("'c-classifier-v2'","'c-classifier-v3'").replace('session.setActiveTools(', 'session.setActiveToolsByName(');(ROOT/'c-classifier-v3.mjs').write_text(s,encoding='utf-8')
