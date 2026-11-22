from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app/lib/engine_service.dart')
a=p.read_text(encoding='utf8').splitlines()
for i,l in enumerate(a):
 if any(t in l for t in ['engineHeapNodeOptions(', "'NODE_OPTIONS'", '...lens.environment', 'launcher.start(', 'EngineLaunchSpec(']):
  print('\n---',i+1)
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-10),min(len(a),i+23))))
