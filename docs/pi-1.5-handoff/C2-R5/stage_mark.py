import hashlib
import json
from pathlib import Path
import shlex
import subprocess

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
base='/data/data/'+pkg+'/files'
root=base+'/c2r5-probe'
project=base+'/c2r5-project'
stage='/data/local/tmp/pipocket-c2-r5-mark'
index=root+'/npm/node_modules/pi-lens/dist/index.js'
rows=[]
def run(name,args):
    p=subprocess.run(args,capture_output=True,timeout=90)
    (out/('mark-stage-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('mark-stage-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':args,'exit':p.returncode})
    (out/'mark-stage-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(name,p.returncode,flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name,cmd): return run(name,[adb,'-s',serial,'shell',cmd])
def runas(name,cmd): return shell(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if run('avd',[adb,'-s',serial,'emu','avd','name']).splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
processes=shell('processes','ps -A -o USER,PID,PPID,NAME,ARGS')
if 'ndk_translation_program_runner_binfmt_misc_arm64' in '\n'.join(x for x in processes.splitlines() if pkg in x): raise RuntimeError('node still running')
if runas('before-hash','sha256sum '+shlex.quote(index)).split()[0] != hashlib.sha256((task/'lens-lsp-recovery-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('unexpected lens')
shell('make-stage','test ! -e '+shlex.quote(stage)+' && mkdir '+shlex.quote(stage)+' && chmod 755 '+shlex.quote(stage))
for name,source in [('index.js',task/'lens-mark-diagnostic.js'),('faux.ts',out/'lsp_faux.ts')]: run('push-'+name,[adb,'-s',serial,'push',str(source),stage+'/'+name])
shell('stage-mode','chmod 644 '+shlex.quote(stage)+'/*')
cmd=' && '.join(['test ! -e '+shlex.quote(project),'mkdir '+shlex.quote(project),'cp '+shlex.quote(root+'/sample.ts')+' '+shlex.quote(project+'/sample.ts'),'cp '+shlex.quote(root+'/tsconfig.json')+' '+shlex.quote(project+'/tsconfig.json'),'mv '+shlex.quote(root+'/lens-tree-trace.jsonl')+' '+shlex.quote(root+'/lens-tree-trace-before-mark.jsonl'),'cp '+shlex.quote(stage+'/index.js')+' '+shlex.quote(index),'cp '+shlex.quote(stage+'/faux.ts')+' '+shlex.quote(base+'/pihome/extensions/c2r5-faux.ts'),'sha256sum '+shlex.quote(index)+' '+shlex.quote(project+'/sample.ts')])
actual=runas('install',cmd).splitlines()[0].split()[0]
if actual!=hashlib.sha256((task/'lens-mark-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('candidate mismatch')
shell('cleanup','rm -r '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
