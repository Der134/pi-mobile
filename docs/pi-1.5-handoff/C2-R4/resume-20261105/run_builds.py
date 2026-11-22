import hashlib,json,os,subprocess,sys,tomllib
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=task/'ast-grep'
lock=src/'Cargo.lock'
data=tomllib.loads(lock.read_text(encoding='utf-8'))
rows=[]
for p in data['package']:
 if p.get('source','').startswith('registry+'):
  matches=list((task/'cargo/registry/cache').glob('*/'+p['name']+'-'+p['version']+'.crate'))
  actual=hashlib.sha256(matches[0].read_bytes()).hexdigest() if len(matches)==1 else None
  rows.append({'name':p['name'],'version':p['version'],'expected':p.get('checksum'),'actual':actual,'files':len(matches),'match':actual==p.get('checksum') and len(matches)==1})
 elif p.get('source'):
  rows.append({'name':p['name'],'version':p['version'],'source':p['source'],'match':False})
(out/'crate-integrity.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print('lock packages',len(rows),'bad',sum(not x['match'] for x in rows),flush=True)
if any(not x['match'] for x in rows): raise SystemExit('incomplete checksum closure')
tool=task/'rustup/toolchains/1.90.0-x86_64-pc-windows-msvc/bin'
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'C2_AST_SOURCE':str(src),'C2_AST_COMMIT':'48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a',
'C2_AST_LOCK_SHA256':hashlib.sha256(lock.read_bytes()).hexdigest(),'C2_RUST_VERSION':'1.90.0',
'C2_CARGO':str(tool/'cargo.exe'),'C2_RUSTC':str(tool/'rustc.exe'),
'C2_CARGO_HOME':str(task/'cargo'),'RUSTUP_HOME':str(task/'rustup'),
'PATH':str(tool)+os.pathsep+env.get('PATH','')})
results=[]
for n in (1,2):
 env['C2_BUILD_OUTPUT']=str(task/('build-'+str(n)))
 with (out/('build-driver-'+str(n)+'.stdout')).open('wb') as so,(out/('build-driver-'+str(n)+'.stderr')).open('wb') as se:
  try: code=subprocess.run([sys.executable,str(out/'build_ast_android.py')],env=env,cwd=src,stdout=so,stderr=se,timeout=2400).returncode
  except (OSError,subprocess.TimeoutExpired) as e: se.write(str(e).encode());code=None
 results.append({'build':n,'exit':code,'output':env['C2_BUILD_OUTPUT']})
 (out/'build-driver-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 print('build',n,'exit',code,flush=True)
 if code!=0: break
