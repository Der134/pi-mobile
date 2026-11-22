from pathlib import Path
import json,os,subprocess,shutil,hashlib,sys,tempfile

out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(json.loads((out/'temporary-root.json').read_text())['root'])
canonical='--canonical' in sys.argv
nonblocking='--nonblocking' in sys.argv or canonical
result=out/('host-canonical-v2' if canonical else 'host-nonblocking') if nonblocking else out
result.mkdir(exist_ok=True)
node='D:/Programs/nodejs/node.exe'
src=(project/'docs/pi-1.5-handoff/C2-R5/matrix_faux.ts').read_text(encoding='utf8')
src=src.replace("const root='/data/data/com.pipocket.pipoc.debug/files/c2r5-matrix';", "const root=process.env.C2_MATRIX_ROOT!;")
src=src.replace("setTimeout(async()=>{try{", "setTimeout(async()=>{try{")
src=src.replace("'Run isolated Android tool matrix.'", "'Run isolated fixed-candidate host tool matrix.'")
if nonblocking:
 src=src.replace("'[typescript:2322]'", "'[typescript:6133]'").replace("match[4]==='2322'", "match[4]==='6133'")
if canonical:
 src=src.replace("rule:match[4],tool:match[3]", "rule:match[3]+':'+match[4],tool:'lsp'")
 src=src.replace("set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'}),call('lens_diagnostic_mark',{...identity,disposition:'suppress'})]);", "set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);")
 src=src.replace("} else if(phase===3){\n      phase=4;\n      set([call('lens_diagnostics'", "} else if(phase===3){\n      phase=4;\n      set([call('lens_diagnostic_mark',{...identity,disposition:'suppress'})]);\n      setTimeout(()=>pi.sendUserMessage('Suppress the refreshed independent diagnostic.'),2000);\n    } else if(phase===4){\n      phase=5;\n      set([call('lens_diagnostics'")
 src=src.replace("} else if(phase===4){\n      const after", "} else if(phase===5){\n      const after").replace("      phase=5;\n      set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);\n      setTimeout(()=>pi.sendUserMessage('Refresh restored diagnostic.')", "      phase=6;\n      set([call('lens_diagnostics',{paths:['sample.ts'],mode:'full'})]);\n      setTimeout(()=>pi.sendUserMessage('Refresh restored diagnostic.')")
(result/'matrix-faux.ts').write_text(src,encoding='utf8')
shutil.copyfile(result/'matrix-faux.ts',work/'agent/extensions/probe-faux.ts')
event_path=work/'cwd/matrix-events.jsonl'
if event_path.exists():event_path.unlink()
(work/'agent/settings.json').write_text('{}',encoding='utf8')
(work/'repro/host-matrix.mjs').write_text('''import fs from 'node:fs';
import path from 'node:path';
import {beginSession} from './w4-rpc.mjs';
const root=process.env.W4_ROOT;
const eventPath=path.join(root,'cwd/matrix-events.jsonl');
const s=beginSession({args:['--approve','-e',process.env.C2_LENS]});
let complete=false;
try {
 const started=Date.now();
 while(Date.now()-started<210000){
  if(fs.existsSync(eventPath)&&fs.readFileSync(eventPath,'utf8').includes('"fixture_final"')) {complete=true;break;}
  await s.sleep(500);
 }
 if(!complete){await s.request({type:'abort'},10000);throw new Error('matrix final event absent within 210s');}
}catch(e){fs.writeFileSync(path.join(root,'logs/matrix-failure.txt'),String(e));process.exitCode=1;}
finally{
 await s.finish(path.join(root,'logs/matrix-rpc.json'));
 fs.writeFileSync(path.join(root,'logs/matrix-completion.json'),JSON.stringify({complete},null,2));
}
''',encoding='utf8')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(work),'W4_NODE':node,'W4_CLI':str(work/'engine/pi-apk/dist/cli.js'),'C2_LENS':str(work/'candidate/package/npm/node_modules/pi-lens/dist/index.js'),'C2_MATRIX_ROOT':str(work/'cwd'),'HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'TEMP':str(work/'tmp'),'TMP':str(work/'tmp'),'TMPDIR':str(work/'tmp'),'PI_LENS_HOME':str(work/'lens-home'),'PI_LENS_DISABLE_TOOL_INSTALL':'1','TSSERVER_PATH':str(work/'lens-home/tools/node_modules/typescript/lib/tsserver.js')})
if canonical:
 fresh=Path(tempfile.mkdtemp(prefix='lens-home-canonical-',dir=work))
 shutil.copytree(work/'candidate/package/tools',fresh/'tools',dirs_exist_ok=True)
 shutil.copytree(work/'lens-home/tools/node_modules/.bin',fresh/'tools/node_modules/.bin',dirs_exist_ok=True)
 env['PI_LENS_HOME']=str(fresh)
 env['TSSERVER_PATH']=str(fresh/'tools/node_modules/typescript/lib/tsserver.js')
args=[node,str(work/'repro/host-matrix.mjs')]
record={'argv':args,'cwd':str(work/'cwd'),'lensHome':env['PI_LENS_HOME'],'candidateIndexSha256':hashlib.sha256(Path(env['C2_LENS']).read_bytes()).hexdigest(),'scope':'Windows fixed candidate with host-only ast-grep packages; no Android inference'}
try:
 p=subprocess.run(args,cwd=work/'cwd',env=env,capture_output=True,timeout=250)
 record['exit']=p.returncode;so=p.stdout;se=p.stderr
except subprocess.TimeoutExpired as e:
 record['exit']=None;record['error']='timeout';so=e.stdout or b'';se=e.stderr or b''
(result/'host-matrix-stdout.log').write_bytes(so);(result/'host-matrix-stderr.log').write_bytes(se)
(result/'host-matrix-command.json').write_text(json.dumps(record,indent=2),encoding='utf8')
for p in (work/'logs').glob('*'):
 if p.is_file():shutil.copyfile(p,result/p.name)
for name in ['matrix-events.jsonl','sample.ts']:
 p=work/'cwd'/name
 if p.exists():shutil.copyfile(p,result/name)
for name in ['sessionstart.log','extension.log']:
 p=work/'lens-home'/name
 if p.exists():shutil.copyfile(p,result/name)
print(json.dumps(record),flush=True)
raise SystemExit(record['exit'] if record['exit'] is not None else 1)
