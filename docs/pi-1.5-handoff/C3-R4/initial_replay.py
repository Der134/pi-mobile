import hashlib,json,os,pathlib,shutil,subprocess,time
out=pathlib.Path(__file__).parent.resolve(); root=pathlib.Path((out/'temp-path.txt').read_text().strip()); app=root/'repo/app'; dart=r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe'; flutter=r'F:\flutter-sdk\bin\flutter.bat'
env=dict(os.environ,TEMP=str(root),TMP=str(root),DART_SUPPRESS_ANALYTICS='true')
def run(name,cmd):
 t=time.time(); p=subprocess.run(cmd,cwd=app,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE); (out/(name+'.stdout')).write_bytes(p.stdout);(out/(name+'.stderr')).write_bytes(p.stderr)
 return {'name':name,'argv':cmd,'cwd':str(app),'exit':p.returncode,'seconds':round(time.time()-t,3)}
lock=app/'pubspec.lock'; original=lock.read_bytes(); checks=[run('pub-offline',[flutter,'pub','get','--offline','--enforce-lockfile'])]; after=lock.read_bytes(); same=original.replace(b'\r\n',b'\n')==after.replace(b'\r\n',b'\n')
if not same or checks[0]['exit']!=0: raise RuntimeError('offline dependency or lock failure')
lock.write_bytes(original)
shutil.copyfile(out.parent/'lead/C3-R3-review/replay-device-trace.dart',app/'replay-device-trace.dart')
checks.append(run('device-replay-before',[dart,'run','replay-device-trace.dart',str(out.parent/'C3-R3'),'--assert-three']))
(out/'initial-commands.json').write_text(json.dumps({'lockHash':hashlib.sha256(original).hexdigest(),'lockTextEquivalent':same,'checks':checks},indent=2),encoding='utf-8');print(json.dumps(checks,indent=2))
