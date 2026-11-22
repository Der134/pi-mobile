from pathlib import Path
import hashlib,json,os,subprocess,sys,time
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text());app=Path(meta['app']);repo=Path(meta['repo'])
label=sys.argv[1];assert label in ['before','after']
argv=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','app/test/logic/local_commands_test.dart']
start=time.monotonic();p=subprocess.run(argv,cwd=repo,capture_output=True,timeout=60)
(OUT/(label+'-pure.stdout')).write_bytes(p.stdout);(OUT/(label+'-pure.stderr')).write_bytes(p.stderr)
record={'classification':'FACT','argv':argv,'cwd':str(repo),'exit':p.returncode,'seconds':round(time.monotonic()-start,3),
 'hintSha256':hashlib.sha256((app/'lib/local_commands.dart').read_bytes()).hexdigest(),
 'testSha256':hashlib.sha256((app/'test/logic/local_commands_test.dart').read_bytes()).hexdigest()}
(OUT/(label+'-pure-command.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record));sys.exit(p.returncode)
