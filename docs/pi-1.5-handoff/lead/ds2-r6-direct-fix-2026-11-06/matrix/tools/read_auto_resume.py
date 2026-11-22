from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib/engine_service.dart')
s=p.read_text(encoding='utf8').splitlines()
for i,line in enumerate(s):
 if 'Future<bool> autoResumeIfNeeded(' in line:
  print('\n'.join(f'{j+1}: {s[j]}' for j in range(i,min(len(s),i+100))))
