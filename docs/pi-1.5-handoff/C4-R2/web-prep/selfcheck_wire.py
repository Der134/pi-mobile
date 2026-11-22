import hashlib, importlib.util, json, pathlib, subprocess, sys, tarfile, threading
sys.dont_write_bytecode=True
here=pathlib.Path(__file__).resolve().parent
workspace=here.parents[3]
asset=workspace/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz'
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c'
manifest={}
with tarfile.open(asset,'r:gz') as archive:
    for member in archive:
        if not member.isfile() or not member.name.startswith('pi-apk/node_modules/openai/'):
            continue
        relative=pathlib.PurePosixPath(member.name).relative_to('pi-apk/node_modules/openai')
        if relative.suffix not in ('.js','.mjs','.cjs','.json') and relative.name!='LICENSE':
            continue
        data=archive.extractfile(member).read()
        target=here/'host-sdk'/str(relative)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
        manifest[str(relative)]={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
assert json.loads((here/'host-sdk/package.json').read_text(encoding='utf-8'))['version']=='7.19.0'
(here/'HOST-SDK-SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
spec=importlib.util.spec_from_file_location('controlled_server',here/'controlled_server.py')
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
server=module.make_server(0,here/'wire-selfcheck/server')
thread=threading.Thread(target=server.serve_forever,daemon=True)
thread.start()
try:
    argv=[sys.argv[1],str(here/'selfcheck_wire.mjs'),str(here/'host-sdk/index.mjs'),f'http://127.0.0.1:{server.server_port}',str(here/'wire-selfcheck/result.json')]
    result=subprocess.run(argv,cwd=workspace,capture_output=True,timeout=30)
    (here/'wire-selfcheck/stdout').write_bytes(result.stdout)
    (here/'wire-selfcheck/stderr').write_bytes(result.stderr)
    record={'argv':argv,'cwd':str(workspace),'exit':result.returncode,'scope':'host fixed OpenAI SDK SSE only; tool messages are explicit placeholders, not product evidence',
            'inputAssetSha256':hashlib.sha256(asset.read_bytes()).hexdigest(),'openaiVersion':'7.19.0','sdkRuntimeFiles':len(manifest)}
    (here/'wire-selfcheck/command.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record))
    sys.exit(result.returncode)
finally:
    server.shutdown()
    server.server_close()
    thread.join()
