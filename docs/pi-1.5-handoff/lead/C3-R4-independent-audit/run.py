import hashlib,json,zipfile,tempfile,subprocess,os
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
P=ROOT/'docs/pi-1.5-handoff/C3-R4'
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(n,x): (OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
checks=[]
for rel,h in [('final/candidate-source.zip','d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e'),
 ('final/pipocket-C3-R4-debug.apk','eec9bcfbe5175984016d3f56e28306b2e2fac609e6a1ca25d0bfcd00fdd0a771'),
 ('trace/pipocket-C3-R4-trace-debug.apk','b2c324a39e1f594679ae9a1e8dc02db99468291507a46a33750c2cef45619ce6')]:
 p=P/rel; actual=sha(p.read_bytes());assert actual==h
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 checks.append({'path':rel,'sha256':actual,'crc':True})
save('inputs.json',checks)
t=Path(tempfile.mkdtemp(prefix='pipocket-c3-r4-independent-'));save('temporary-root.json',{'root':str(t)})
with zipfile.ZipFile(P/'final/candidate-source.zip') as z:
 assert len(z.namelist())==600
 assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and Path(n).name.lower()!='auth.json' for n in z.namelist())
 z.extractall(t/'repo')
(t/'tmp').mkdir()
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(TEMP=str(t/'tmp'),TMP=str(t/'tmp'),TMPDIR=str(t/'tmp'),C3_ABORT_TRACE=str(ROOT/'docs/pi-1.5-handoff/C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl'))
cmds=[]
def run(n,args):
 p=subprocess.run(args,cwd=t/'repo/app',env=env,capture_output=True,timeout=180)
 (OUT/(n+'.stdout')).write_bytes(p.stdout);(OUT/(n+'.stderr')).write_bytes(p.stderr)
 cmds.append({'name':n,'args':args,'cwd':str(t/'repo/app'),'exit':p.returncode});save('commands.json',cmds)
 print(n,p.returncode,flush=True);return p.returncode
lock=t/'repo/app/pubspec.lock';original=lock.read_bytes()
assert run('pub',['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile'])==0
assert lock.read_bytes().replace(b'\r\n',b'\n')==original.replace(b'\r\n',b'\n');lock.write_bytes(original)
assert run('wiring',['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','test/runtime/c3_abort_wiring_test.dart','--reporter','expanded'])==0
