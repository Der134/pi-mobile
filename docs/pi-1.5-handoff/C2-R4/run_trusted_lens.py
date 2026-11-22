import json,os,shutil,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
work=Path(r'C:\Users\12648\AppData\Local\Temp\pi-c2-r4-lsp-20261105-001\lens-run')
home=work/'lens-home-trusted';home.mkdir(exist_ok=False)
shutil.copytree(work/'lens-home/tools',home/'tools')
shutil.copyfile(out/'lens_probe.mjs',work/'repro/lens_probe.mjs')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(work),'W4_NODE':r'D:\Programs\nodejs\node.exe','W4_CLI':str(work/'engine/pi-apk/dist/cli.js'),'C2_LENS':str(work/'agent/npm/node_modules/pi-lens/dist/index.js'),'HOME':str(work/'home'),'USERPROFILE':str(work/'home'),'TEMP':str(work/'tmp'),'TMP':str(work/'tmp'),'TMPDIR':str(work/'tmp'),'PI_LENS_HOME':str(home),'PI_LENS_DISABLE_TOOL_INSTALL':'1','C2_APPROVE':'1'})
args=[env['W4_NODE'],str(work/'repro/lens_probe.mjs')]
try:
 p=subprocess.run(args,cwd=work/'cwd',env=env,capture_output=True,timeout=210);code=p.returncode;stdout=p.stdout;stderr=p.stderr
except subprocess.TimeoutExpired as e:code=None;stdout=e.stdout or b'';stderr=(e.stderr or b'')+b'\ntimeout'
target=out/'lens-host-trusted';target.mkdir(exist_ok=False)
(target/'stdout').write_bytes(stdout);(target/'stderr').write_bytes(stderr)
for f in (work/'logs').glob('*'):
 if f.is_file():shutil.copyfile(f,target/f.name)
for name in ['sessionstart.log','extension.log']:
 p=home/name
 if p.is_file():shutil.copyfile(p,target/name)
(target/'command.json').write_text(json.dumps({'argv':args,'cwd':str(work/'cwd'),'exit':code,'pi_cli_args':['--mode','rpc','--no-session','--offline','--approve','-e',env['C2_LENS']],'PI_LENS_HOME':str(home),'PI_LENS_DISABLE_TOOL_INSTALL':'1'},indent=2),encoding='utf-8')
print('trusted runner exit',code)
