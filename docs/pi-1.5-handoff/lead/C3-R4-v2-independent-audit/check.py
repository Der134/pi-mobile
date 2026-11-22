import hashlib,json,os,shutil,subprocess,tempfile,zipfile
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[3]
P=ROOT/'docs/pi-1.5-handoff/C3-R4'
sha=lambda b:hashlib.sha256(b).hexdigest()
def save(n,x): (OUT/n).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf8')
archive=P/'final-v2/candidate-source.zip'
assert sha(archive.read_bytes())=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
t=Path(tempfile.mkdtemp(prefix='pipocket-c3v2-independent-'));save('temporary-root.json',{'root':str(t)})
with zipfile.ZipFile(P/'final/candidate-source.zip') as a,zipfile.ZipFile(archive) as b:
 assert b.testzip() is None and set(a.namelist())==set(b.namelist())
 changes=[n for n in a.namelist() if a.read(n)!=b.read(n)]
 assert set(changes)=={'app/lib/chat_reducer.dart','app/test/runtime/c3_abort_wiring_test.dart'}
 assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and Path(n).name.lower()!='auth.json' for n in b.namelist())
 b.extractall(t/'repo');save('source-check.json',{'archiveSha256':sha(archive.read_bytes()),'members':len(b.namelist()),'changed':changes})
(t/'tmp').mkdir()
env={k:v for k,v in os.environ.items() if not any(x in k.upper() for x in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
env.update(TEMP=str(t/'tmp'),TMP=str(t/'tmp'),TMPDIR=str(t/'tmp'),C3_ABORT_TRACE=str(ROOT/'docs/pi-1.5-handoff/C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl'))
records=[]
def run(name,args):
 p=subprocess.run(args,cwd=t/'repo/app',env=env,capture_output=True,timeout=180)
 (OUT/(name+'.stdout')).write_bytes(p.stdout);(OUT/(name+'.stderr')).write_bytes(p.stderr)
 records.append({'name':name,'args':args,'cwd':str(t/'repo/app'),'exit':p.returncode});save('commands.json',records)
 print(name,p.returncode,flush=True);return p.returncode
app=t/'repo/app';lock=app/'pubspec.lock';original=lock.read_bytes()
assert run('pub',['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile'])==0
assert lock.read_bytes().replace(b'\r\n',b'\n')==original.replace(b'\r\n',b'\n');lock.write_bytes(original)
assert run('wiring',['F:/flutter-sdk/bin/flutter.bat','test','--no-pub','test/runtime/c3_abort_wiring_test.dart','--reporter','expanded'])==0
shutil.copyfile(ROOT/'docs/pi-1.5-handoff/lead/C3-R4-independent-audit/terminal_probe.dart',app/'terminal_probe.dart')
assert run('terminal',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','terminal_probe.dart',str(ROOT/'docs/pi-1.5-handoff/C3-R3/phone-c1-trace-success/engine-rpc-trace.jsonl'),'--assert-idempotent'])==0
