from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk/node_modules/jiti/lib/jiti.d.cts')
for i,l in enumerate(p.read_text(encoding='utf8').splitlines(),1):
 if any(k in l.lower() for k in ('transform','source','cache','interface jiti')):print(i,l)
