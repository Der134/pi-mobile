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
stage='/data/local/tmp/pipocket-c2-r5-matrix.ts'
rows=[]
def run(name,args):
    p=subprocess.run(args,capture_output=True,timeout=90)
    (out/('matrix-stage-'+name+'.stdout')).write_bytes(p.stdout)
    (out/('matrix-stage-'+name+'.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':args,'exit':p.returncode})
    (out/'matrix-stage-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(name,p.returncode,flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name,cmd): return run(name,[adb,'-s',serial,'shell',cmd])
def runas(name,cmd): return shell(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if run('avd',[adb,'-s',serial,'emu','avd','name']).splitlines()[0]!='pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
processes=shell('processes','ps -A -o USER,PID,PPID,NAME,ARGS')
if 'ndk_translation_program_runner_binfmt_misc_arm64' in '\n'.join(x for x in processes.splitlines() if pkg in x): raise RuntimeError('node still running')
apk=shell('package-path','pm path '+pkg).splitlines()[0]
if not apk.startswith('package:') or not apk.endswith('/base.apk'): raise RuntimeError('unexpected package path')
native=apk[len('package:'):-len('/base.apk')]+'/lib/arm64/libast_grep.so'
if runas('cli-hash','sha256sum '+shlex.quote(native)).split()[0]!='ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def': raise RuntimeError('unexpected CLI')
shell('check-stage','test ! -e '+shlex.quote(stage))
run('push',[adb,'-s',serial,'push',str(out/'matrix_faux.ts'),stage])
shell('mode','chmod 644 '+shlex.quote(stage))
sample='export function alpha(value: number): number {\n  return value;\n}\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n'
tsconfig='{"compilerOptions":{"strict":true,"noEmit":true},"include":["sample.ts"]}\n'
cmd=' && '.join(['test ! -e '+shlex.quote(project),'test ! -e '+shlex.quote(base+'/bin/ast-grep'),'mkdir '+shlex.quote(project),'ln -s '+shlex.quote(native)+' '+shlex.quote(base+'/bin/ast-grep'),'printf '+shlex.quote(sample)+' > '+shlex.quote(project+'/sample.ts'),'printf '+shlex.quote(tsconfig)+' > '+shlex.quote(project+'/tsconfig.json'),'cp '+shlex.quote(stage)+' '+shlex.quote(base+'/pihome/extensions/c2r5-faux.ts'),'sha256sum '+shlex.quote(project+'/sample.ts')])
runas('install',cmd)
shell('cleanup','rm '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
