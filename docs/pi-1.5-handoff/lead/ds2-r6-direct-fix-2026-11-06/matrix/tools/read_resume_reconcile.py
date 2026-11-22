from pathlib import Path
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib')
for file,start,end in [('engine_service.dart',900,970),('main.dart',110,145)]:
  a=(root/file).read_text(encoding='utf8').splitlines();print('\nFILE',file)
  print('\n'.join(f'{i+1}: {a[i]}' for i in range(start-1,min(len(a),end))))
for i,line in enumerate(a if False else (root/'engine_service.dart').read_text(encoding='utf8').splitlines()):
 if 'reconcile(' in line:
  b=(root/'engine_service.dart').read_text(encoding='utf8').splitlines()
  print('\n'.join(f'{j+1}: {b[j]}' for j in range(max(0,i-5),min(len(b),i+70))))
