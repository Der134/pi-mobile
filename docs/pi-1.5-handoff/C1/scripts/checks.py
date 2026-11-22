from run import *
p=SHARED/'pipocket/app/.dart_tool/package_config.json';q=ROOT/'baseline/app/.dart_tool/package_config.json';q.parent.mkdir(exist_ok=True);shutil.copyfile(p,q);save('dart-package-config-input.json',{'source':str(p),'sha256':digest(p),'copySha256':digest(q)})
r=run('logic-stable',['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'baseline/tools/run-logic-tests.ps1')],ROOT/'baseline',timeout=3600);print(r)
r=run('analyze-stable',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze'],ROOT/'baseline/app',timeout=600);print(r)
