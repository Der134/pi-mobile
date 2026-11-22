from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
lines=p.read_text(encoding='utf8').splitlines()
print('\n'.join(f'{j+1}: {lines[j]}' for j in range(37235,37370)))
