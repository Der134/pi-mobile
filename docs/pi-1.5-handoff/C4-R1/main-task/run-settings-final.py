import datetime, hashlib, json, os, pathlib, subprocess, sys
root = pathlib.Path(sys.argv[1]).resolve()
here = pathlib.Path(__file__).resolve().parent
log = root/'logs/final-settings'
log.mkdir(parents=True,exist_ok=True)
env = dict(os.environ,W4_ROOT=str(root),W4_CLI=str(root/'runtime/pi-apk/dist/cli.js'),W4_NODE=sys.argv[2],C4_DART=sys.argv[3],TMPDIR=str(root/'tmp'))
argv = [sys.argv[2],str(here/'replay-settings-files.mjs')]
record = {'name':'settings-files','argv':argv,'cwd':str(root),'startedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'indexSha256':hashlib.sha256((root/'runtime/npm/node_modules/pi-powerline-footer/index.ts').read_bytes()).hexdigest()}
p = subprocess.run(argv,cwd=root,env=env,capture_output=True,timeout=180)
(log/'stdout').write_bytes(p.stdout)
(log/'stderr').write_bytes(p.stderr)
record.update(exit=p.returncode,expectedExit=0,endedUtc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(log/'command.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
print(json.dumps(record))
sys.exit(p.returncode)
