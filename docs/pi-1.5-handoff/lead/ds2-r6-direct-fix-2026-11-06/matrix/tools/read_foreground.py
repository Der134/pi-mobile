from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib/engine_service.dart')
lines=p.read_text(encoding='utf8').splitlines()
for i,line in enumerate(lines):
    if 'Future<void> refreshAssetsStaleness' in line:
        print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-4),min(len(lines),i+25))))
