from pathlib import Path
import datetime, hashlib, json, os, shutil, subprocess, tempfile, zipfile

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
DS=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
mf=DS/'SHA256.json'
assert sha(mf)=='5897d58ee84762af367fea28bd0e30099d6bc9d7c0c0e19e3db9f41cf9657e95'
data=json.loads(mf.read_text(encoding='utf-8-sig'))
rows=data.get('files',data.get('members',data.get('rows')))
assert len(rows)==82
for repeat in range(2):
    for r in rows:
        p=DS/r['path'];assert p.resolve().is_relative_to(DS.resolve())
        assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'].lower(),r['path']
assert {p.relative_to(DS).as_posix() for p in DS.rglob('*') if p.is_file() and p!=mf}=={r['path'] for r in rows}
WORK=Path(tempfile.mkdtemp(prefix='pi15-ds1close-'))
(OUT/'TEMP.json').write_text(json.dumps({'root':str(WORK),'createdAt':datetime.datetime.now().astimezone().isoformat(),'ownership':'DS1 closeout only'},indent=2),encoding='utf8')
for name,repo in [('root',PROJECT),('app',PROJECT/'pipocket')]:
    p=subprocess.run(['git','-C',str(repo),'status','--porcelain=v1','-uno'],capture_output=True,check=True)
    (OUT/(name+'-before.txt')).write_bytes(p.stdout)
source=PROJECT/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert sha(source)=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and Path(n).name!='auth.json' and not n.endswith('.keystore') for n in z.namelist())
    z.extractall(WORK/'repo')
records=[]
for name in ['product-app-settings-lock-R1-R2-cumulative.patch','tests-settings-lock-R1-R2-cumulative.patch']:
    patch=DS/'patches'/name
    for flags in [['--check'],[]]:
        argv=['git','-c','core.autocrlf=false','apply',*flags,str(patch)]
        p=subprocess.run(argv,cwd=WORK/'repo',capture_output=True)
        records.append({'argv':argv,'exit':p.returncode,'stderr':p.stderr.decode('utf8',errors='replace')})
        assert p.returncode==0,p.stderr
for path in (DS/'files').rglob('*'):
    if path.is_file():assert path.read_bytes()==(WORK/'repo'/path.relative_to(DS/'files')).read_bytes(),str(path)
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['TOKEN','SECRET','API_KEY','CREDENTIAL'])}
cmd=['F:/flutter-sdk/bin/flutter.bat','pub','get','--offline','--enforce-lockfile']
p=subprocess.run(cmd,cwd=WORK/'repo/app',env=env,capture_output=True,timeout=90)
(OUT/'pub.stdout').write_bytes(p.stdout);(OUT/'pub.stderr').write_bytes(p.stderr);assert p.returncode==0,p.stderr
(OUT/'INPUTS.json').write_text(json.dumps({'manifestSha256':sha(mf),'members':len(rows),'doubleRead':True,'sourceSha256':sha(source),'patchCommands':records,'pubExit':p.returncode},indent=2),encoding='utf8')
prep=(DS/'checks/fixtures/prep_cases.py').read_text(encoding='utf8')
old='ROOT = Path(r"C:\\Users\\12648\\AppData\\Local\\Temp\\pi15-ds1r2-20261105-230106")'
assert old in prep
prep=prep.replace(old,'ROOT = Path('+repr(str(WORK/'fixtures'))+')')
fixture_script=WORK/'prep_cases.py';fixture_script.write_text(prep,encoding='utf8')
p=subprocess.run(['python','-B',str(fixture_script)],env=env,capture_output=True,timeout=60)
(OUT/'fixtures.stdout').write_bytes(p.stdout);(OUT/'fixtures.stderr').write_bytes(p.stderr);assert p.returncode==0,p.stderr
print(json.dumps({'work':str(WORK),'verifiedMembers':len(rows),'apply':True,'pub':p.returncode}))
