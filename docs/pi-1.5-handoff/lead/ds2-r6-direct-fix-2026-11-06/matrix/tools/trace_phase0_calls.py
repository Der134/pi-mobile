from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
a=p.read_text(encoding='utf8').splitlines()
needles=['function getProjectDataDir(', 'function drainProjectDataDirMigrations(', 'function cleanStaleTsBuildInfo2(', 'function readLatestProjectSequenceAsync(', 'function sweepDeadEphemeralDataDirs(', 'function resolveSnapshotRoot(', 'function readSequenceAndHydrateFreshSnapshot(']
for i,line in enumerate(a):
 if any(n in line for n in needles):
  print('\n---',i+1)
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-2),min(len(a),i+80))))
