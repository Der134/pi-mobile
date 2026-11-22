import hashlib,json,os,subprocess,tempfile
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path(tempfile.mkdtemp(prefix='pipocket-c2-r4-resume-'))
(out/'task-path.txt').write_text(str(task),encoding='utf-8')
records=[]
env=dict(os.environ); env['GIT_TERMINAL_PROMPT']='0'
def run(name,args,cwd):
 try:
  p=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=300)
  code,so,se=p.returncode,p.stdout,p.stderr
 except (OSError,subprocess.TimeoutExpired) as e:
  code,so,se=None,getattr(e,'stdout',None) or b'',str(e).encode()
 (out/(name+'.stdout')).write_bytes(so); (out/(name+'.stderr')).write_bytes(se)
 records.append({'name':name,'cwd':str(cwd),'argv':list(map(str,args)),'exit':code})
 (out/'source-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,code,flush=True)
 if code!=0: raise SystemExit(1)
 return so.decode('utf-8',errors='replace').strip()
run('clone',['git','clone','--depth','1','--branch','0.51.0','https://github.com/ast-grep/ast-grep.git',str(task/'ast-grep')],task)
src=task/'ast-grep'
head=run('source-head',['git','rev-parse','HEAD^{commit}'],src)
tag=run('source-tag',['git','rev-parse','refs/tags/0.51.0^{commit}'],src)
run('source-status',['git','status','--porcelain=v1'],src)
if head!=tag or head!='48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a': raise SystemExit('unexpected commit')
result={'source':str(src),'commit':head}
for name in ['Cargo.lock','Cargo.toml','rust-toolchain.toml','rust-toolchain','crates/cli/Cargo.toml']:
 p=src/name
 if p.exists(): result[name]={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'text':p.read_text(encoding='utf-8') if p.name in ['rust-toolchain.toml','rust-toolchain'] else None}
ndk=Path(r'D:\Android\sdk\ndk\28.2.13676358')
result['ndk']={'exists':ndk.exists(),'source_properties':(ndk/'source.properties').read_text(encoding='utf-8') if (ndk/'source.properties').exists() else None}
(out/'source-info.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2),flush=True)
