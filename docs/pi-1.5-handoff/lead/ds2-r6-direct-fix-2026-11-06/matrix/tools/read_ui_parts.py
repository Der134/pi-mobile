from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib')
print('paths',list(base.rglob('*engine*page*.dart')), list(base.rglob('*engine*view*.dart')))
for file in ['ui/engine_page.dart']:
 p=base/file
 if not p.exists(): continue
 lines=p.read_text(encoding='utf8').splitlines()
 print('\nFILE',file)
 for i,line in enumerate(lines):
  if any(s in line for s in ['EngineStatus.running','PiSignatureStrip','status.addListener','status.removeListener','class EngineViewModel','facts.running']):
   print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(i-4,0),min(i+9,len(lines)))))
