from run import *
base={'compilerOptions':{'noEmit':True,'strict':True,'skipLibCheck':True,'module':'NodeNext','moduleResolution':'NodeNext','target':'ES2023','types':['node']}}
for name,files in [('host',['host.ts']),('schema',['schema.ts']),('sdk-negative',['sdk-negative.ts'])]:
 j=json.loads(json.dumps(base));j['files']=files
 if name=='host':j['compilerOptions']['paths']={'@earendil-works/pi-ai':['./node_modules/@earendil-works/pi-coding-agent/dist/core/extensions/pi-ai-extension-view.d.ts']}
 (ROOT/'types'/('tsconfig-'+name+'.json')).write_text(json.dumps(j,indent=2),encoding='utf-8')
 r=run('types-'+name,['D:/Programs/nodejs/node.exe',str(ROOT/'types/node_modules/typescript/bin/tsc'),'-p','tsconfig-'+name+'.json','--pretty','false'],ROOT/'types',timeout=120);print(r)
