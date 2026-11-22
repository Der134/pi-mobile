import datetime, hashlib, json, os, pathlib, subprocess, sys

root = pathlib.Path(sys.argv[1]).resolve()
here = pathlib.Path(__file__).resolve().parent
logs = root/'logs/final-checks'
logs.mkdir(parents=True,exist_ok=True)
env = dict(os.environ,W4_ROOT=str(root),W4_CLI=str(root/'runtime/pi-apk/dist/cli.js'),W4_NODE=sys.argv[2],C4_DART=sys.argv[3],TMPDIR=str(root/'tmp'))
tests = [('queue-stash',['replay-powerline.mjs','after'],0),('state',['replay-state.mjs'],0),('widgets-off',['replay-powerline.mjs','after','--widgets-off'],0),('queue-boundaries',['replay-queue-boundaries.mjs'],0),('disabled',['replay-disabled.mjs','after'],0),('settings-files',['replay-settings-files.mjs'],0)]
results = []
index = root/'runtime/npm/node_modules/pi-powerline-footer/index.ts'
before = hashlib.sha256(index.read_bytes()).hexdigest()
for name, args, expected in tests:
    argv = [sys.argv[2],str(here/args[0]),*args[1:]]
    started = datetime.datetime.now(datetime.timezone.utc).isoformat()
    p = subprocess.run(argv,cwd=root,env=env,capture_output=True,timeout=180)
    (logs/f'{name}.stdout').write_bytes(p.stdout)
    (logs/f'{name}.stderr').write_bytes(p.stderr)
    result = {'name':name,'argv':argv,'cwd':str(root),'startedUtc':started,'exit':p.returncode,'expectedExit':expected,'indexSha256':before}
    results.append(result)
    (logs/'commands.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print(json.dumps(result),flush=True)
    if p.returncode != expected: sys.exit(1)
after = hashlib.sha256(index.read_bytes()).hexdigest()
assert before == after
(logs/'result.json').write_text(json.dumps({'indexSha256':after,'checks':results,'sourceUnchanged':True},indent=2),encoding='utf-8')
