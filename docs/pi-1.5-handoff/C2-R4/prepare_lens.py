import hashlib,json,os,shutil,subprocess,tarfile
from pathlib import Path
root=Path(__file__).resolve().parents[3]; out=Path(__file__).resolve().parent
temp=Path(r'C:\Users\12648\AppData\Local\Temp\pi-c2-r4-lsp-20261105-001')
work=temp/'lens-run'; work.mkdir(exist_ok=False)
for name in ['agent/extensions','home','cwd','tmp','repro','logs','engine','lens-home/tools/node_modules/.bin']:(work/name).mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
archives=[(root/'docs/pi-1.5-handoff/C3/fixed-npm.tgz',work/'agent','44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'),(root/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz',work/'engine','65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c')]
for archive,target,expected in archives:
 if sha(archive)!=expected: raise RuntimeError('archive hash mismatch '+str(archive))
 with tarfile.open(archive,'r:gz') as tar:
  members=tar.getmembers()
  if any(Path(x.name).name.lower()=='auth.json' for x in members): raise RuntimeError('archive contains auth.json, refusing extraction')
  tar.extractall(target,members=members,filter='data')
for name in ['typescript','typescript-language-server']:
 shutil.copytree(temp/'node_modules'/name,work/'lens-home/tools/node_modules'/name)
bins=work/'lens-home/tools/node_modules/.bin'
for name,target in [('typescript-language-server','typescript-language-server/lib/cli.mjs'),('tsc','typescript/bin/tsc')]:
 (bins/(name+'.cmd')).write_text('@echo off\r\n"D:\\Programs\\nodejs\\node.exe" "%~dp0\\..\\'+target.replace('/','\\')+'" %*\r\n',encoding='ascii')
repro=root/'docs/pi-1.5-handoff/W4/packages/evidence/repro'
shutil.copyfile(repro/'w4-rpc.mjs',work/'repro/w4-rpc.mjs')
shutil.copyfile(repro/'w1-faux.ts',work/'agent/extensions/probe-faux.ts')
shutil.copyfile(out/'lens_probe.mjs',work/'repro/lens_probe.mjs')
shutil.copyfile(temp/'probe/workspace/sample.ts',work/'cwd/sample.ts')
(work/'agent/settings.json').write_text('{}',encoding='utf-8')
lens=work/'agent/npm/node_modules/pi-lens'
package=json.loads((lens/'package.json').read_text(encoding='utf-8'))
if package['version']!='4.4.8':raise RuntimeError('wrong lens version')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(work),'W4_NODE':r'D:\Programs\nodejs\node.exe','W4_CLI':str(work/'engine/pi-apk/dist/cli.js'),'C2_LENS':str(lens/'dist/index.js'),'HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'TEMP':str(work/'tmp'),'TMP':str(work/'tmp'),'TMPDIR':str(work/'tmp'),'PI_LENS_HOME':str(work/'lens-home'),'PI_LENS_DISABLE_TOOL_INSTALL':'1'})
args=[env['W4_NODE'],str(work/'repro/lens_probe.mjs')]
record={'cwd':str(work/'cwd'),'argv':args,'lens_version':package['version'],'lens_sha256':sha(lens/'dist/index.js'),'pi_tgz_sha256':archives[1][2],'fixed_npm_sha256':archives[0][2],'paths':{k:env[k] for k in ['W4_ROOT','W4_CLI','C2_LENS','PI_LENS_HOME','PI_LENS_DISABLE_TOOL_INSTALL']}}
(out/'lens-setup.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
try:
 p=subprocess.run(args,cwd=work/'cwd',env=env,capture_output=True,timeout=210)
 (out/'lens-host.stdout').write_bytes(p.stdout); (out/'lens-host.stderr').write_bytes(p.stderr); record['exit']=p.returncode
except subprocess.TimeoutExpired as e:
 (out/'lens-host.stdout').write_bytes(e.stdout or b''); (out/'lens-host.stderr').write_bytes(e.stderr or b'');record['exit']=None;record['error']='timeout 210s'
(out/'lens-command.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
logs=out/'lens-host';logs.mkdir(exist_ok=False)
for f in (work/'logs').glob('*'):
 if f.is_file():shutil.copyfile(f,logs/f.name)
print('lens command exit',record.get('exit'))
