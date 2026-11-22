from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/test/runtime/engine_readiness_test.dart')
a=p.read_text(encoding='utf8').splitlines()
for i,l in enumerate(a):
 if 'probeTimeoutMs' in l or 'returning to foreground while a check' in l:
  print('\n'.join(f'{j+1}: {a[j]}' for j in range(max(0,i-4),min(len(a),i+8))))
