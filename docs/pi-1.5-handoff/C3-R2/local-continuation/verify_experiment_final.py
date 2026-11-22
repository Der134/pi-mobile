import pathlib,subprocess,time,json,shutil
out=pathlib.Path(__file__).parent
temp=pathlib.Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-C3-local-_94o9h7v')
app=temp/'startup-candidate'/'app'
test=app/'test'/'runtime'
late=test/'startup_late_test.dart'
s=late.read_text(encoding='utf8').replace("import 'package:pipocket/engine_runtime_deps.dart';\n",'').replace("'data':{}","'data':<String, dynamic>{}")
late.write_text(s,encoding='utf8')
timeout=test/'startup_timeout_test.dart'
s=timeout.read_text(encoding='utf8').replace("import 'dart:async';\n",'')
timeout.write_text(s,encoding='utf8')
real=out/'startup_real_retry_test.dart'
s=real.read_text(encoding='utf8').replace("      await fx.dispose();","      for (final p in launcher.processes) { await p.dispose(); }\n      await fx.dispose();").replace("  });\n}","  }, timeout: const Timeout(Duration(seconds: 90)));\n}")
real.write_text(s,encoding='utf8')
shutil.copyfile(real,test/'startup_real_retry_test.dart')
shutil.copyfile(late,out/'startup_late_test_analyzed.dart')
shutil.copyfile(timeout,out/'startup_timeout_test_analyzed.dart')
check=temp/'patch-validation'
patch=out/'startup-retry-experimental.patch'
results=[]
for name,cmd in [('patch_check',['git','apply','--check',str(patch)]),('patch_apply',['git','apply',str(patch)])]:
 p=subprocess.run(cmd,cwd=check,capture_output=True,text=True)
 results.append({'name':name,'exit':p.returncode,'stderr':p.stderr})
results.append({'name':'patch_byte_match','value':(check/'app/lib/engine_service.dart').read_bytes()==(app/'lib/engine_service.dart').read_bytes()})
for name,cmd in [('analyze',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','analyze']),('runtime',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/startup_real_retry_test.dart','test/runtime/startup_auto_retry_test.dart','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','--reporter','expanded'])]:
 t=time.time()
 with (out/('experiment-final-'+name+'.log')).open('w',encoding='utf8') as f:
  p=subprocess.run(cmd,cwd=app,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':name,'argv':cmd,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-t,3)})
 (out/'experiment-final-checks.json').write_text(json.dumps(results,indent=2),encoding='utf8')
 print(name,p.returncode,flush=True)
print(json.dumps(results),flush=True)
