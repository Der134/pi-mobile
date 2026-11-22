import json, os, pathlib, shutil, subprocess, tarfile
ROOT=pathlib.Path(r'F:\workspace\pi-mobile'); SOURCE=ROOT/'docs/pi-1.5-handoff/C2'; OUT=pathlib.Path(os.environ.get('C2_OUTPUT',str(SOURCE)))
W=pathlib.Path(json.loads((OUT/'work-location.json').read_text())['work'])
run_name=os.environ.get('C2_RUN','host-run')
if not run_name.startswith('host-run') or any(c in run_name for c in '/\\:'): raise ValueError('invalid C2_RUN')
R=W/run_name; R.mkdir()
for n in ['agent/extensions','home','cwd','tmp','repro','logs','engine']: (R/n).mkdir(parents=True,exist_ok=True)
repro=ROOT/'docs/pi-1.5-handoff/W4/packages/evidence/repro'
shutil.copyfile(repro/'w4-rpc.mjs',R/'repro/w4-rpc.mjs')
shutil.copyfile(repro/'w1-faux.ts',R/'agent/extensions/probe-faux.ts')
shutil.copyfile(SOURCE/'lens-probe.mjs',R/'repro/lens-probe.mjs')
shutil.copyfile(ROOT/'docs/pi-1.5-handoff/W4/packages/evidence/workspace/sample.ts',R/'cwd/sample.ts')
(R/'agent/settings.json').write_text('{}',encoding='utf-8')
with tarfile.open(W/'pipocket/app/assets/engine/pi.tgz','r:gz') as tf: tf.extractall(R/'engine',filter='data')
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update({'W4_ROOT':str(R),'W4_NODE':r'D:\Programs\nodejs\node.exe','W4_CLI':str(R/'engine/pi-apk/dist/cli.js'),
 'C2_LENS':str(W/'agent/npm/node_modules/pi-lens/dist/index.js'),'HOME':str(R/'home'),'USERPROFILE':str(R/'home'),
 'TEMP':str(R/'tmp'),'TMP':str(R/'tmp'),'TMPDIR':str(R/'tmp')})
args=[env['W4_NODE'],str(R/'repro/lens-probe.mjs')]
p=subprocess.run(args,cwd=R/'cwd',env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=220)
logs=OUT/'logs'/run_name; logs.mkdir()
(logs/'stdout').write_bytes(p.stdout); (logs/'stderr').write_bytes(p.stderr)
for f in (R/'logs').glob('*'): shutil.copyfile(f,logs/f.name)
(logs/'command.json').write_text(json.dumps({'cwd':str(R/'cwd'),'argv':args,'exit':p.returncode,'W4_CLI':env['W4_CLI'],'C2_LENS':env['C2_LENS']},indent=2),encoding='utf-8')
print('exit',p.returncode)
raise SystemExit(p.returncode)
