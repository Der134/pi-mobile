import json,os,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
env=dict(os.environ);env['GIT_TERMINAL_PROMPT']='0'
records=[]
def run(name,args,cwd):
 p=subprocess.run(args,cwd=cwd,env=env,capture_output=True,timeout=300)
 (out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'argv':args,'cwd':str(cwd),'exit':p.returncode})
 (out/'lsp-source-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
 print(name,p.returncode,flush=True)
 if p.returncode: raise SystemExit(1)
run('lsp-clone',['git','clone','--depth','1','--branch','v5.3.0','https://github.com/typescript-language-server/typescript-language-server.git',str(task/'lsp-source')],task)
run('lsp-head',['git','rev-parse','HEAD^{commit}'],task/'lsp-source')
run('lsp-tag',['git','rev-parse','refs/tags/v5.3.0^{commit}'],task/'lsp-source')
run('lsp-status',['git','status','--porcelain=v1'],task/'lsp-source')
