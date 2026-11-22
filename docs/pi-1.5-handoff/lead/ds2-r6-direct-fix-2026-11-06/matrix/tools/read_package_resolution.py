from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk')
p=base/'dist/core/package-manager.js';a=p.read_text(encoding='utf8').splitlines()
for lo,hi in [(1030,1135)]:print('\n'.join(f'{j+1}: {a[j]}' for j in range(lo-1,min(len(a),hi))))
for q in (base/'dist/bundle').rglob('*.js'):
 s=q.read_text(encoding='utf8');n=s.find('PIPOCKET_LENS_PACKAGE_ROOT')
 if n>=0:
  print('\nBUNDLE',q.relative_to(base),'offset',n);print(s[max(0,n-1200):n+1800])
