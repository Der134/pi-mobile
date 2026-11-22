import hashlib, json, os, shutil, subprocess, sys, tarfile
from pathlib import Path
out = Path(__file__).resolve().parent
root = out.parents[3]
task = Path((out / 'analysis-task-path.txt').read_text(encoding='utf8').strip())
mark = '--mark' in sys.argv
prefix = 'host-mark-' if mark else 'host-'
work = task / ('host-probe-mark' if mark else 'host-probe')
work.mkdir(exist_ok=False)
for name in ['agent/extensions','home','cwd','tmp','repro','logs','engine','lens-home/tools/node_modules/.bin']:
    (work / name).mkdir(parents=True, exist_ok=True)
def sha(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024), b''): h.update(b)
    return h.hexdigest()
def extract(tar_path, dest):
    with tarfile.open(tar_path, 'r:gz') as t:
        members = t.getmembers()
        if any(Path(m.name).name.lower() == 'auth.json' for m in members): raise RuntimeError('auth.json archive member rejected')
        t.extractall(dest, members=members, filter='data')
pi = root/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'
expected='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
if sha(pi) != expected: raise RuntimeError('pi asset hash mismatch')
extract(pi,work/'engine')
pack = root/'docs/pi-1.5-handoff/lead/C2-R3-review/offline-lsp'
specs=[('typescript','5.9.3','10e108c9cf7d5f2879053dff18515fb405abf2ccef63eaaf017d9c571687a1d3'),('typescript-language-server','5.3.0','398cacc17fff2108652e7b4050e3182008d17063246b3fea7dcf5fae2ce1560e')]
for name,version,expected in specs:
    archive=pack/(name+'-'+version+'.tgz')
    if sha(archive)!=expected: raise RuntimeError('package hash mismatch: '+name)
    dest=work/'lens-home/tools/node_modules'/name
    extract(archive,work/'tmp')
    (work/'tmp/package').rename(dest)
bins=work/'lens-home/tools/node_modules/.bin'
node=r'D:\Programs\nodejs\node.exe'
for name,target in [('typescript-language-server','typescript-language-server/lib/cli.mjs'),('tsc','typescript/bin/tsc')]:
    (bins/(name+'.cmd')).write_text('@echo off\r\n"'+node+'" "%~dp0\\..\\'+target.replace('/','\\')+'" %*\r\n',encoding='ascii')
repro=root/'docs/pi-1.5-handoff/W4/packages/evidence/repro'
shutil.copyfile(repro/'w4-rpc.mjs',work/'repro/w4-rpc.mjs')
shutil.copyfile(out/'host_faux_marks.ts' if mark else repro/'w1-faux.ts',work/'agent/extensions/probe-faux.ts')
shutil.copyfile(out/'host_probe.mjs',work/'repro/host_probe.mjs')
(work/'agent/settings.json').write_text('{}',encoding='utf8')
(work/'cwd/sample.ts').write_text('export function alpha(value: number): number { return value; }\nconst answer: string = 42;\nconst first = alpha(1);\nconst second = alpha(2);\n',encoding='utf8')
(work/'cwd/tsconfig.json').write_text('{"compilerOptions":{"strict":true},"include":["sample.ts"]}',encoding='utf8')
lens=task/'npm/node_modules/pi-lens/dist/index.js'
if sha(lens)!='59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c': raise RuntimeError('lens hash mismatch')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(work),'W4_NODE':node,'W4_CLI':str(work/'engine/pi-apk/dist/cli.js'),'C2_LENS':str(lens),'C2_MARK_ROOT':str(work),'HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'TEMP':str(work/'tmp'),'TMP':str(work/'tmp'),'TMPDIR':str(work/'tmp'),'PI_LENS_HOME':str(work/'lens-home'),'PI_LENS_DISABLE_TOOL_INSTALL':'1'})
args=[node,str(work/'repro/host_probe.mjs')]
record={'argv':args,'cwd':str(work/'cwd'),'pi_sha256':sha(pi),'lens_sha256':sha(lens),'packages':specs}
try:
    p=subprocess.run(args,cwd=work/'cwd',env=env,capture_output=True,timeout=210)
    record['exit']=p.returncode;so=p.stdout;se=p.stderr
except subprocess.TimeoutExpired as e:
    record['exit']=None;record['error']='timeout';so=e.stdout or b'';se=e.stderr or b''
(out/(prefix+'stdout')).write_bytes(so);(out/(prefix+'stderr')).write_bytes(se)
(out/(prefix+'command.json')).write_text(json.dumps(record,indent=2),encoding='utf8')
for f in (work/'logs').glob('*'):
    if f.is_file():shutil.copyfile(f,out/(prefix+f.name))
for name in ['sessionstart.log','extension.log']:
    f=work/'lens-home'/name
    if f.is_file():shutil.copyfile(f,out/(prefix+name))
print(json.dumps(record,indent=2),flush=True)
raise SystemExit(record['exit'] if record['exit'] is not None else 1)
