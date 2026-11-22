from pathlib import Path
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib')
for p in root.rglob('*.dart'):
 for n,line in enumerate(p.read_text(encoding='utf8').splitlines(),1):
  if 'setAppForeground(' in line or '.reconcile(' in line: print(f'{p.relative_to(root)}:{n}: {line.strip()}')
