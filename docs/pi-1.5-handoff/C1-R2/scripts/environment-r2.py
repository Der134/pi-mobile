from run import *
import platform,datetime
save('ENVIRONMENT.json',{'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'python':platform.python_version(),'platform':platform.platform(),'scope':'C1-R2 Windows host; no physical input/install'})
for name,args in [('node-version',[shutil.which('node'),'--version']),('dart-version',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','--version']),('adb-version',['D:/Android/sdk/platform-tools/adb.exe','version']),('adb-devices',['D:/Android/sdk/platform-tools/adb.exe','devices','-l'])]:
 print(run('r2-env-'+name,args,ROOT/'runtime/cwd',timeout=30))
# No shell or app commands are sent to devices; queue remains untouched.
