from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
a=p.read_text(encoding='utf8').splitlines()
needles=['cleanStaleTsBuildInfo2','function cleanStaleTsBuildInfo(', 'function isEphemeralCheckoutRoot(', 'function findNearestProjectRoot(', 'function projectDataBase(', 'function sweepAtomicWriteStages(']
for i,l in enumerate(a):
 if any(n in l for n in needles):
  print('\n---',i+1)
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-4),min(len(a),i+35))))
