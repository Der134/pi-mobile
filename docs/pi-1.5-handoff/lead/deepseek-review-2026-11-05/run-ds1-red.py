from pathlib import Path
import datetime,json,os,subprocess
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
review=Path(json.loads((out/'DS1-REVIEW-WORK.json').read_text(encoding='utf8'))['root'])
root=work/'ds1-independent';root.mkdir()
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
extra={'DS1_REPRO_ROOT':str(root),'DS1_REPRO_RESULT':str(out/'DS1-ROOT-REPRO.json'),'DS1_NODE':'D:/Programs/nodejs/node.exe','DS1_PI_CLI':str(review/'engine/pi-apk/dist/cli.js'),'DS1_PI_SM':str(review/'engine/pi-apk/dist/core/settings-manager.js')}
for key in ['DS1_NODE','DS1_PI_CLI','DS1_PI_SM']:assert Path(extra[key]).is_file(),key
env.update(extra)
cmd=['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','--reporter','expanded','--concurrency=1','test/host/ds1_lead_startup_fallback_test.dart']
p=subprocess.run(cmd,cwd=review/'candidate/app',env=env,capture_output=True,timeout=75)
(out/'DS1-ROOT-REPRO.stdout').write_bytes(p.stdout);(out/'DS1-ROOT-REPRO.stderr').write_bytes(p.stderr)
(out/'DS1-ROOT-REPRO-COMMAND.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'argv':cmd,'cwd':str(review/'candidate/app'),'probeEnvironmentOnly':extra,'exit':p.returncode},indent=2),encoding='utf8')
assert p.returncode==1
r=json.loads((out/'DS1-ROOT-REPRO.json').read_text(encoding='utf8'))
assert r['realPiStillHoldsLock'] and r['unlockedWriteObserved'] and r['piExit']==0 and r['startError'] is None
assert 'shellPath' not in json.loads(r['afterBoth']) and 'npmCommand' not in json.loads(r['afterBoth'])
print(json.dumps({'productTestExit':p.returncode,'rootIndependentlyReproduced':True,'writtenWhileRealPiLockHeld':True,'lostShellAndNpm':True,'devicesTouched':False}))
