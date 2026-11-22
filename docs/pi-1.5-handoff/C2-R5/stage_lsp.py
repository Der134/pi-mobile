import hashlib
import json
from pathlib import Path
import shlex
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
serial = json.loads((out / 'avd-run.json').read_text())['serial']
adb = r'D:\Android\sdk\platform-tools\adb.exe'
pkg = 'com.pipocket.pipoc.debug'
base = '/data/data/' + pkg + '/files'
root = base + '/c2r5-probe'
stage = '/data/local/tmp/pipocket-c2-r5-lsp'
index = root + '/npm/node_modules/pi-lens/dist/index.js'
tools = base + '/.pi-lens/tools/node_modules'
rows = []
def run(name, args):
    p = subprocess.run(args,capture_output=True,timeout=120)
    (out / ('lsp-stage-' + name + '.stdout')).write_bytes(p.stdout)
    (out / ('lsp-stage-' + name + '.stderr')).write_bytes(p.stderr)
    rows.append({'name':name,'argv':args,'exit':p.returncode})
    (out / 'lsp-stage-commands.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')
    print(name,p.returncode,flush=True)
    if p.returncode: raise RuntimeError(name)
    return p.stdout.decode(errors='replace').strip()
def shell(name, cmd): return run(name,[adb,'-s',serial,'shell',cmd])
def runas(name, cmd): return shell(name,'run-as '+pkg+' sh -c '+shlex.quote(cmd))
if run('avd',[adb,'-s',serial,'emu','avd','name']).splitlines()[0] != 'pipocket_c2_r5_isolated': raise RuntimeError('wrong AVD')
processes = shell('processes','ps -A -o USER,PID,PPID,NAME,ARGS')
if 'ndk_translation_program_runner_binfmt_misc_arm64' in '\n'.join(line for line in processes.splitlines() if pkg in line): raise RuntimeError('node still running')
apk = shell('package-path','pm path '+pkg).splitlines()[0]
if not apk.startswith('package:') or not apk.endswith('/base.apk'): raise RuntimeError('unexpected APK path')
native = apk[len('package:'):-len('/base.apk')] + '/lib/arm64/libast_grep.so'
before = runas('before-hash','sha256sum '+shlex.quote(index)).split()[0]
if before != hashlib.sha256((task / 'lens-realpath-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('unexpected prior lens')
shell('make-stage','test ! -e '+shlex.quote(stage)+' && mkdir '+shlex.quote(stage)+' && chmod 755 '+shlex.quote(stage))
for name,source in [('index.js',task/'lens-lsp-diagnostic.js'),('faux.ts',out/'lsp_faux.ts')]: run('push-'+name,[adb,'-s',serial,'push',str(source),stage+'/'+name])
shell('stage-mode','chmod 644 '+shlex.quote(stage)+'/*')
sample = 'export function alpha(value: number): number { return value; }\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n'
tsconfig = '{"compilerOptions":{"strict":true,"noEmit":true},"include":["sample.ts"]}\n'
cmd = ' && '.join(['test ! -e '+shlex.quote(tools+'/typescript'), 'test ! -e '+shlex.quote(tools+'/typescript-language-server'), 'mkdir -p '+shlex.quote(tools+'/.bin'), 'cp -r '+shlex.quote(root+'/typescript')+' '+shlex.quote(tools+'/typescript'), 'cp -r '+shlex.quote(root+'/typescript-language-server')+' '+shlex.quote(tools+'/typescript-language-server'), 'ln -s ../typescript/bin/tsc '+shlex.quote(tools+'/.bin/tsc'), 'ln -s ../typescript-language-server/lib/cli.mjs '+shlex.quote(tools+'/.bin/typescript-language-server'), 'ln -s '+shlex.quote(native)+' '+shlex.quote(tools+'/.bin/ast-grep'), 'cp '+shlex.quote(stage+'/index.js')+' '+shlex.quote(index), 'cp '+shlex.quote(stage+'/faux.ts')+' '+shlex.quote(base+'/pihome/extensions/c2r5-faux.ts'), 'mv '+shlex.quote(base+'/pihome/extensions/c2r5-tree-probe.ts')+' '+shlex.quote(root+'/tree-probe.disabled'), 'printf '+shlex.quote(sample)+' > '+shlex.quote(root+'/sample.ts'), 'printf '+shlex.quote(tsconfig)+' > '+shlex.quote(root+'/tsconfig.json'), 'sha256sum '+shlex.quote(index)+' '+shlex.quote(root+'/sample.ts')])
actual = runas('install',cmd).splitlines()[0].split()[0]
if actual != hashlib.sha256((task/'lens-lsp-diagnostic.js').read_bytes()).hexdigest(): raise RuntimeError('candidate mismatch')
shell('cleanup','rm -r '+shlex.quote(stage)+' && test ! -e '+shlex.quote(stage))
