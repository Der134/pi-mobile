from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib/engine_service.dart')
s=p.read_text(encoding='utf8').splitlines()
for i in range(1190,1237): print(f'{i+1}: {s[i]}')
for i in range(48,77): print(f'{i+1}: {s[i]}')
