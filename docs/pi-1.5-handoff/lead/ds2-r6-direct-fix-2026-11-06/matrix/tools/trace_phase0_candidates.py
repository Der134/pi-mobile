from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/shortcircuit-candidate.js')
a=p.read_text(encoding='utf8').splitlines()
names=['function runLogCleanup(', 'function readProjectChangesAsync(', 'function getDirectoryMarkers(', 'function sweepOwnStagingFiles(', 'function realIsPidAlive(', 'function classifyTmpDir(', 'function getProjectSnapshotPath(', 'function findNearestProjectRoot(', 'function machineStateDir(']
for i,l in enumerate(a):
 if any(n in l for n in names):
  print('\n---',i+1)
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-2),min(len(a),i+55))))
