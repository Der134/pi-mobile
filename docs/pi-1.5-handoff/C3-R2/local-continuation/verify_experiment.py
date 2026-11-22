import pathlib,subprocess,time,json,hashlib,difflib,shutil
out=pathlib.Path(__file__).parent
temp=pathlib.Path(r'C:\Users\12648\AppData\Local\Temp\pipocket-C3-local-_94o9h7v')
app=temp/'startup-candidate'/'app'
old=out.parent/'startup-experiment'/'app'/'lib'/'engine_service.dart'
new=app/'lib'/'engine_service.dart'
a=old.read_text(encoding='utf8').splitlines(keepends=True)
b=new.read_text(encoding='utf8').splitlines(keepends=True)
patch=''.join(difflib.unified_diff(a,b,fromfile='a/app/lib/engine_service.dart',tofile='b/app/lib/engine_service.dart'))
(out/'startup-retry-experimental.patch').write_text(patch,encoding='utf8',newline='\n')
shutil.copyfile(new,out/'startup-retry-engine_service.dart')
check=temp/'patch-validation'/'app'/'lib'
check.mkdir(parents=True,exist_ok=True)
shutil.copyfile(old,check/'engine_service.dart')
r=subprocess.run(['git','apply','--check',str(out/'startup-retry-experimental.patch')],cwd=check.parent.parent.parent,capture_output=True,text=True)
r2=subprocess.run(['git','apply',str(out/'startup-retry-experimental.patch')],cwd=check.parent.parent.parent,capture_output=True,text=True)
matched=(check/'engine_service.dart').read_bytes()==new.read_bytes() if r2.returncode==0 else False
results=[{'name':'patch_check','exit':r.returncode,'stderr':r.stderr},{'name':'patch_apply','exit':r2.returncode,'stderr':r2.stderr,'byte_match':matched}]
for name,cmd in [('analyze',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','analyze']),('runtime',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/startup_auto_retry_test.dart','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','--reporter','expanded'])]:
 t=time.time()
 with (out/('experiment-'+name+'.log')).open('w',encoding='utf8') as f:
  p=subprocess.run(cmd,cwd=app,stdout=f,stderr=subprocess.STDOUT)
 results.append({'name':name,'argv':cmd,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-t,3)})
 (out/'experiment-checks.json').write_text(json.dumps(results,indent=2),encoding='utf8')
 print(name,p.returncode,flush=True)
print(json.dumps(results),flush=True)
