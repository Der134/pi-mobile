from pathlib import Path
root=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app')
for name,terms in [('lib/engine_service.dart',['Future<void> _probeRpcReadiness','Future<Map<String, dynamic>> _rpc(', 'EnginePending(', 'g.pending.remove(', 'pending.completer','scheduler.timer(timeout']),('test/runtime/engine_lifecycle_test.dart',['class Fake','class Local','class Mock','old_generation_cannot_mutate_new','class Startup','class Native'])]:
 p=root/name;lines=p.read_text(encoding='utf8').splitlines();print('\nFILE',name)
 for i,line in enumerate(lines):
  if any(x in line for x in terms):
   print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-4),min(len(lines),i+20))))
