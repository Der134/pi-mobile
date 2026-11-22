from pathlib import Path
import json,os,subprocess,shutil
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'temporary-root.json').read_text())['root'])
case=out/'host-canonical-v2'
record=json.loads((case/'host-matrix-command.json').read_text())
node='D:/Programs/nodejs/node.exe'
project=out.parents[4]
shutil.copyfile(project/'docs/pi-1.5-handoff/W4/packages/evidence/repro/w1-faux.ts',work/'agent/extensions/probe-faux.ts')
steps=[{'toolCall':{'name':'pi_lens_activate_tools','arguments':{'tools':['lsp_navigation']}}},{'toolCall':{'name':'lsp_navigation','arguments':{'operation':'definition','path':'sample.ts','line':5,'character':15}}},{'toolCall':{'name':'lens_diagnostics','arguments':{'paths':['sample.ts'],'mode':'full'}}},{'text':'Fresh session check complete.'}]
(work/'repro/fresh-session.mjs').write_text('''import fs from 'node:fs';
import path from 'node:path';
import {beginSession} from './w4-rpc.mjs';
const root=process.env.W4_ROOT;
const s=beginSession({args:['--approve','-e',process.env.C2_LENS]});
try {
 await s.sleep(2000);
 const models=await s.request({type:'get_available_models'},30000);
 if(!models.success||!models.data?.models?.some(x=>x.provider==='w1faux'&&x.id==='w1-model'))throw new Error('No isolated faux model; no prompt sent');
 const selected=await s.request({type:'set_model',provider:'w1faux',modelId:'w1-model'},30000);
 if(!selected.success||selected.data?.provider!=='w1faux')throw new Error('Isolated faux selection failed; no prompt sent');
 await s.request({type:'prompt',message:'Inspect session-only disposition reset.'},30000);
 if(!await s.waitFor(o=>o.type==='agent_settled',100000))throw new Error('No settled event');
}catch(e){fs.writeFileSync(path.join(root,'logs/fresh-failure.txt'),String(e));process.exitCode=1;}
finally{await s.finish(path.join(root,'logs/fresh-rpc.json'));}
''',encoding='utf8')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(work),'W4_NODE':node,'W4_CLI':str(work/'engine/pi-apk/dist/cli.js'),'C2_LENS':str(work/'candidate/package/npm/node_modules/pi-lens/dist/index.js'),'W1_FAUX_SCRIPT':json.dumps(steps),'PI_LENS_HOME':record['lensHome'],'PI_LENS_DISABLE_TOOL_INSTALL':'1','TSSERVER_PATH':str(Path(record['lensHome'])/'tools/node_modules/typescript/lib/tsserver.js'),'HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'TEMP':str(work/'tmp'),'TMP':str(work/'tmp'),'TMPDIR':str(work/'tmp')})
p=subprocess.run([node,str(work/'repro/fresh-session.mjs')],env=env,cwd=work/'cwd',capture_output=True,timeout=150)
(case/'fresh-stdout.log').write_bytes(p.stdout);(case/'fresh-stderr.log').write_bytes(p.stderr)
shutil.copyfile(work/'logs/fresh-rpc.json',case/'fresh-rpc.json')
rpc=json.loads((case/'fresh-rpc.json').read_text(encoding='utf8'))
diag=[x['obj'] for x in rpc['transcript'] if x['obj'].get('type')=='tool_execution_end' and x['obj'].get('toolName')=='lens_diagnostics']
assert len(diag)==1
e=diag[0];d=e['result']['details'];text='\n'.join(x.get('text','') for x in e['result']['content'])
checks={'processExit':p.returncode==0,'engineExit':rpc['exit']=={'code':0,'signal':None},'typeScriptConfirmed':d.get('lspFilesConfirmed')==1,'deferResetAdvisoryCount':d.get('totalAdvisories')==2,'deferredAnswerVisible':"'answer' is declared but its value is never read." in text,'persistentSuppressedFirstHidden':"'first' is declared but its value is never read." not in text,'blockingErrorPreserved':d.get('totalBlocking')==1 and '[typescript:2322]' in text}
(case/'FRESH-SESSION-CHECKS.json').write_text(json.dumps({'scope':'Windows process restart in isolated state only; no Android conclusion','checks':checks,'details':d},indent=2),encoding='utf8')
print(json.dumps(checks))
raise SystemExit(0 if all(checks.values()) else 1)
