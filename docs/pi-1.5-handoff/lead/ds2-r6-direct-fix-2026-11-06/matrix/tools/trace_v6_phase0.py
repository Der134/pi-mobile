from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
a=p.read_text(encoding='utf8').splitlines()
needles=['phase0 workspace diagnostics observation enabled','session_start sequence:', 'session_start startup mode:', 'auto-install ensure ${toolId}: start','session_start: project trust']
for i,line in enumerate(a):
 if any(n in line for n in needles):
  print('\n---',i+1)
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-8),min(len(a),i+90))))
