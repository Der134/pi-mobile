from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/lens-source/package/npm/node_modules/pi-lens/dist/index.js')
lines=p.read_text(encoding='utf-8').splitlines()
for i,l in enumerate(lines):
    if any(x in l for x in ['function getLastEnsureResolutionSource(', 'function getInstallAttempt(', 'function getInstallFailureReason(']):
        print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-3), min(len(lines),i+28))))
