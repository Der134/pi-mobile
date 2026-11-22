import json
from pathlib import Path
import shlex
import subprocess

out=Path(__file__).resolve().parent
serial=json.loads((out/'avd-run.json').read_text())['serial']
adb=r'D:\Android\sdk\platform-tools\adb.exe'
pkg='com.pipocket.pipoc.debug'
base='/data/data/'+pkg+'/files'
project=base+'/c2r5-matrix'
stage='/data/local/tmp/pipocket-c2-r5-matrix-retry.ts'
rows=[]
def run(name,args):
    p=subprocess.run(args,capture_output=True,timeout=90)
    (out/('matrix-retry-stage-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('matrix-retry-stage-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':args,'exit':p.returncode})
    (out/'matrix-retry-stage-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(name,p.returncode,flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name,cmd): return run(name,[adb,'-s',serial,'shell',cmd])
def runas(name,cmd): return shell(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if run('avd',[adb,'-s',serial,'emu','avd','name']).splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
ps=shell('processes','ps -A -o USER,PID,PPID,NAME,ARGS')
if 'ndk_translation_program_runner_binfmt_misc_arm64' in '\n'.join(x for x in ps.splitlines() if pkg in x): raise RuntimeError('node still running')
shell('check','test ! -e '+shlex.quote(stage))
run('push',[adb,'-s',serial,'push',str(out/'matrix_faux.ts'),stage])
shell('mode','chmod 644 '+shlex.quote(stage))
marker='{"name":"c2r5-matrix","version":"1.0.0","private":true}\n'
cmd=' && '.join(['test ! -e '+shlex.quote(project+'/package.json'),'test ! -e '+shlex.quote(project+'/matrix-events-first.jsonl'),'mv '+shlex.quote(project+'/matrix-events.jsonl')+' '+shlex.quote(project+'/matrix-events-first.jsonl'),'printf '+shlex.quote(marker)+' > '+shlex.quote(project+'/package.json'),'cp '+shlex.quote(stage)+' '+shlex.quote(base+'/pihome/extensions/c2r5-faux.ts'),'sha256sum '+shlex.quote(project+'/sample.ts')+' '+shlex.quote(project+'/package.json')])
runas('install',cmd)
shell('cleanup','rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
