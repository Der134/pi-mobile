from pathlib import Path
import re
p=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
for m in sorted(set(re.findall(r'from ["\']([^"\']+)["\']',p.read_text(encoding='utf8')))):
    if not m.startswith(('.', 'node:')): print(m)
