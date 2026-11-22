from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk/node_modules')
for p in base.glob('jiti*'):
 print(p)
 for q in p.glob('*'): print(' ',q.name,q.stat().st_size)
