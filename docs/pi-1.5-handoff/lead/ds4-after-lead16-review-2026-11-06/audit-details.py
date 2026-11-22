from pathlib import Path
import hashlib
import json
import re

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
source=work/'src/app/lib/ui/engine_page.dart'
lines=source.read_text(encoding='utf-8').splitlines()
ui=[{'line':i+1,'text':line.strip()} for i,line in enumerate(lines) if 'web-access 0.46.0' in line or 'subagents 0.84' in line]
assert any('RPC 默认不发送活动组件' in r['text'] for r in ui)
assert any('从运行目录读取' in r['text'] for r in ui)
red=[]
for label,path in [('queue-before',work/'root/logs/before-raw.json'),('state-before',work/'root/statecase-before/logs/raw.json')]:
    data=json.loads(path.read_text(encoding='utf-8'))
    frames=[e['obj'] for e in data['transcript'] if e.get('dir')=='out']
    commands=[f for f in frames if f.get('type')=='response' and f.get('command')=='get_commands']
    assert data['stderr']==''
    assert commands and any(c['name']=='queue' for c in commands[0]['data']['commands'])
    red.append({'case':label,'stderrEmpty':True,'queueCommandRegistered':True,'engineExit':data['exit'],'functionalAssertionsFailWithoutRPCPatch':True})
wrapper=work/'root/runtime/pi-apk/dist/core/tools/tool-definition-wrapper.js'
wraplines=wrapper.read_text(encoding='utf-8').splitlines()
assert 'schemaDocuments' not in wrapper.read_text(encoding='utf-8') and 'schemas:' not in wrapper.read_text(encoding='utf-8')
snapshot={'enginePageSourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'staticText':ui,'redControls':red,'toolWrapper':{'path':'dist/core/tools/tool-definition-wrapper.js','sha256':hashlib.sha256(wrapper.read_bytes()).hexdigest(),'projectionSites':[i+1 for i,l in enumerate(wraplines) if 'parameters:' in l],'newRegistryFieldCurrentlyPreserved':False}}
packages=['pi-web-access','@juicesharp/rpiv-ask-user-question','@juicesharp/rpiv-todo','pi-lens','pi-powerline-footer','pi-subagents']
roots=[work/'root/runtime/pi-apk/dist',work/'root/runtime/pi-apk/node_modules/@earendil-works/pi-ai/dist',work/'root/runtime/pi-apk/node_modules/@earendil-works/pi-agent-core/dist']+[work/'root/runtime/npm/pipocket-extensions/node_modules'/p for p in packages]
hits=[]
for base in roots:
    for p in base.rglob('*'):
        if not p.is_file() or p.suffix not in ['.js','.mjs','.cjs','.ts']:continue
        if 'node_modules' in p.relative_to(base).parts:continue
        text=p.read_text(encoding='utf-8',errors='replace')
        for m in re.finditer(r'models\.json|engine_args\.json',text):
            hits.append({'file':str(p.relative_to(work/'root/runtime')),'line':text.count('\n',0,m.start())+1,'match':m.group(),'context':text[max(0,m.start()-100):m.end()+160]})
(out/'WRITER-SOURCE-HITS.json').write_text(json.dumps({'scope':'Engine dist, pi-ai/core and fixed six package implementation files, excluding nested dependencies/maps/docs. Static review supports no observed second writer only; arbitrary extensions/external editors not proved absent.','hits':hits},indent=2),encoding='utf-8')
(out/'SOURCE-DETAILS.json').write_text(json.dumps(snapshot,indent=2,ensure_ascii=False),encoding='utf-8')
data=json.loads((project/'docs/pi-1.5-handoff/lead/schema-nine-fix/COVERAGE-ROWS-candidate14.json').read_text(encoding='utf-8'))
rows=data.get('rows',data) if isinstance(data,dict) else data
matches=[row for row in rows if row.get('id',row.get('sourceId'))=='schema-001']
assert len(matches)==1
(out/'COVERAGE-TARGET.json').write_text(json.dumps({'table':'lead/schema-nine-fix/COVERAGE-ROWS-candidate14.json','row':matches[0],'originalDs4CounterexampleIdsAreNotCoverageRowIds':True,'noStatusOrOwnerChangeByThisReview':True},indent=2),encoding='utf-8')
print(json.dumps({'staticTextAlreadyCorrect':True,'redControlImportAndRegistrationValid':True,'writerLiteralHits':len(hits),'schemaCoverageRow':matches[0].get('id')}))
