from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
a=p.read_text(encoding='utf8').splitlines()
for start,end in [(124790,125020)]:
 print('\n'.join(f'{j+1}: {a[j]}' for j in range(start-1,min(len(a),end))))
