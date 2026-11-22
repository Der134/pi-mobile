from pathlib import Path
import json
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
terms=['pipocket-lens-assets','pipocket-extensions/node_modules/pi-lens','PIPOCKET_LENS_PACKAGE_ROOT','pi-lens/dist/index.js','sourceInfo','get_commands']
for p in list(root.glob('*.json'))+list((root/'lens-v6-raw').glob('*.json')):
 try: data=json.loads(p.read_text(encoding='utf8'))
 except:continue
 def walk(v,loc=''):
  if isinstance(v,dict):
   for k,x in v.items():walk(x,loc+'/'+str(k))
  elif isinstance(v,list):
   for i,x in enumerate(v):walk(x,loc+'/'+str(i))
  elif isinstance(v,str) and any(t in v for t in terms):
   print(str(p.relative_to(root)),loc,v[:600].replace('\n','\\n'))
 walk(data)
