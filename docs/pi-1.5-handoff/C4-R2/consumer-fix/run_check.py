from pathlib import Path
import hashlib,json,os,subprocess,sys,time

OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);repo=Path(meta['repo']);app=Path(meta['app']);name=sys.argv[1]
assert name in ['analyze','logic']
for part in ['checks-tmp','checks-support','checks-evidence']:(owned/part).mkdir(exist_ok=True)
env=dict(os.environ,CI='true',DART_SUPPRESS_ANALYTICS='true',FLUTTER_SUPPRESS_ANALYTICS='true',PUB_CACHE='C:/Users/12648/AppData/Local/Pub/Cache',
         TEMP=str(owned/'checks-tmp'),TMP=str(owned/'checks-tmp'),TMPDIR=str(owned/'checks-tmp'),C1_R2_SUPPORT=str(owned/'checks-support'),C1_R2_EVIDENCE=str(owned/'checks-evidence'))
argv=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze'] if name=='analyze' else ['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(repo/'tools/run-logic-tests.ps1')]
cwd=app if name=='analyze' else repo
start=time.monotonic()
with (OUT/(name+'.stdout')).open('wb') as stdout,(OUT/(name+'.stderr')).open('wb') as stderr:
    p=subprocess.run(argv,cwd=cwd,env=env,stdout=stdout,stderr=stderr,timeout=600)
result={'classification':'FACT','argv':argv,'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.monotonic()-start,3),'providerSha256':hashlib.sha256((app/'lib/ui/providers_page.dart').read_bytes()).hexdigest()}
(OUT/(name+'-command.json')).write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
sys.exit(p.returncode)
