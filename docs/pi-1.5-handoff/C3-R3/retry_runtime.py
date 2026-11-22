import pathlib,os,subprocess,json,time,hashlib,sys
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip());app=temp/'repo/app'
support=temp/'settings-host-support';support.mkdir(exist_ok=False)
evidence=out/'settings-host-evidence';evidence.mkdir(exist_ok=False)
env=dict(os.environ,TEMP=str(temp/'test-tmp'),TMP=str(temp/'test-tmp'),TMPDIR=str(temp/'test-tmp'),C1_R2_SUPPORT=str(support),C1_R2_EVIDENCE=str(evidence),DART_SUPPRESS_ANALYTICS='true')
cmd=[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','test/host/settings_manager_host.dart','--reporter','expanded']
start=time.time()
with (out/'runtime-retry.stdout').open('wb') as a,(out/'runtime-retry.stderr').open('wb') as b:
 p=subprocess.run(cmd,cwd=app,env=env,stdout=a,stderr=b)
row={'name':'runtime-retry','argv':cmd,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-start,3),'support':str(support),'evidence':str(evidence)}
(out/'runtime-retry.json').write_text(json.dumps(row,indent=2),encoding='utf8')
print(json.dumps(row),flush=True)
raise SystemExit(p.returncode)
