from pathlib import Path
import hashlib,json,os,shutil,subprocess,tempfile,time

OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
APP=Path(os.environ.get('C3_PIPELINE_APP',r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-lead-nlv58upu/repo/app'))
CLI=Path(os.environ.get('C3_PIPELINE_CLI',r'C:/Users/12648/AppData/Local/Temp/pipocket-c3-large-rootcause-xe3h8ksn/engine/pi-apk/dist/cli.js'))
FIXTURE=PROJECT/'docs/pi-1.5-handoff/C3-R4/final/device-fixture/faux-server.mjs'
PROBE=PROJECT/'docs/pi-1.5-handoff/C3-R3/c1-device-fixture-slow/probe-c1-r2.ts'
IMAGE=PROBE.parent/'image.png'
NODE='D:/Programs/nodejs/node.exe'
FLUTTER='F:/flutter-sdk/bin/flutter.bat'
WORK=Path(tempfile.mkdtemp(prefix='pipocket-c3-pipeline-'))
sha=lambda b:hashlib.sha256(b).hexdigest()
save=lambda n,obj:(OUT/n).write_text(json.dumps(obj,indent=2),encoding='utf8')
save('temporary-root.json',{'root':str(WORK),'existingFrozenApp':str(APP),'existingRuntime':str(CLI)})
for path in [APP/'lib/engine_service.dart',APP/'lib/session_manager.dart',APP/'lib/chat_reducer.dart',FIXTURE,PROBE,IMAGE,CLI]:
    assert path.is_file(),str(path)
tracked=[APP/'lib/engine_service.dart',APP/'lib/session_manager.dart',APP/'lib/chat_reducer.dart',APP/'test/runtime/engine_lifecycle_test.dart',APP/'test/runtime/session_runtime_test.dart',APP/'pubspec.lock']
before={str(p):sha(p.read_bytes()) for p in tracked}
expected={'engine_service.dart':'2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317','session_manager.dart':'95ea1aae2375d8fe847ed9774141b3235b4aee7a6ec51ff6394aa8d6688b5723','chat_reducer.dart':'c0c09b1ffd3c8eceb65fa876311297aa0b3bce5791703598eaec788ce1ed59fa'}
assert all(sha((APP/'lib'/name).read_bytes())==value for name,value in expected.items())
save('inputs.json',{'sourceHashes':before,'fixtureSha256':sha(FIXTURE.read_bytes()),'extensionOriginalSha256':sha(PROBE.read_bytes()),'imageSha256':sha(IMAGE.read_bytes()),'cliSha256':sha(CLI.read_bytes())})
server_report=OUT/'SERVER-METADATA.json'
env={k:v for k,v in os.environ.items() if not any(s in k.upper() for s in ['API_KEY','TOKEN','SECRET','CREDENTIAL'])}
server=subprocess.Popen([NODE,str(OUT/'safe_fixture_server.mjs'),str(FIXTURE),str(WORK/'server-log'),str(server_report)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
try:
    ready=json.loads(server.stdout.readline().decode('utf8'))
    assert ready['ready']
    port=ready['port']
    extension=WORK/'probe-c1-r2.ts'
    text=PROBE.read_text(encoding='utf8')
    assert text.count('127.0.0.1:18765')==1
    extension.write_text(text.replace('127.0.0.1:18765',f'127.0.0.1:{port}'),encoding='utf8')
    test=WORK/'pipeline_test.dart'
    template=(OUT/'pipeline_test.template.dart').read_text(encoding='utf8')
    test.write_text(template.replace('__APP_URI__',APP.as_uri()),encoding='utf8')
    config={'node':NODE,'cli':str(CLI),'extension':str(extension),'image':str(IMAGE),'support':str(WORK/'support'),'workspace':str(WORK/'workspace'),'result':str(OUT/'PIPELINE-RESULT.json')}
    save('test-config.json',config)
    config_path=WORK/'config.json';config_path.write_text(json.dumps(config),encoding='utf8')
    env['C3_PIPELINE_CONFIG']=str(config_path)
    started=time.monotonic()
    args=[FLUTTER,'test','--no-pub',str(test),'--reporter','expanded']
    result=subprocess.run(args,cwd=APP,env=env,capture_output=True,timeout=240)
    (OUT/'pipeline.stdout').write_bytes(result.stdout);(OUT/'pipeline.stderr').write_bytes(result.stderr)
    save('COMMAND.json',{'argv':args,'cwd':str(APP),'exit':result.returncode,'elapsedSeconds':time.monotonic()-started})
    print('flutter pipeline',result.returncode,flush=True)
finally:
    if server.poll() is None:
        server.stdin.write(b'stop\n');server.stdin.flush()
    stdout,stderr=server.communicate(timeout=15)
    (OUT/'server.stdout').write_bytes(stdout);(OUT/'server.stderr').write_bytes(stderr)
    save('server-command.json',{'exit':server.returncode,'source':str(FIXTURE),'onlyLogDestinationChanged':True,'rawArchived':False})
after={str(p):sha(p.read_bytes()) for p in tracked}
save('source-stability.json',{'before':before,'after':after,'allMatch':before==after})
assert before==after
metadata=json.loads(server_report.read_text(encoding='utf8'))
assert len(metadata['requests'])==2
assert all(r['c1ToolDeclared'] for r in metadata['requests'])
assert [r['followup'] for r in metadata['requests']]==[False,True]
assert not (WORK/'server-log/requests.jsonl').exists()
if result.returncode:raise SystemExit(result.returncode)
report=json.loads((OUT/'PIPELINE-RESULT.json').read_text(encoding='utf8'))
assert report['settledReached'] and report['finalAssistantObserved'] and len(report['cards'])==3
print(json.dumps({'requests':2,'actualToolDeclared':True,'settledReached':True,'cards':3,'rawArchived':False}),flush=True)
