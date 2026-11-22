from run import *
import platform
r=[]
for name,exe,args in [('node','D:/Programs/nodejs/node.exe',['--version']),('python',sys.executable,['--version']),('dart','F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe',['--version']),('adb','D:/Android/sdk/platform-tools/adb.exe',['version'])]:
 command=run('final-tool-'+name,[exe,*args],ROOT);r.append({'name':name,'path':exe,'sha256':digest(exe),'versionOutput':(OUT/('logs/final-tool-'+name+'.stdout')).read_text(encoding='utf-8-sig'),'exitCode':command['exitCode']})
save('TOOLCHAIN.json',r)
print([(x['name'],x['exitCode']) for x in r])
