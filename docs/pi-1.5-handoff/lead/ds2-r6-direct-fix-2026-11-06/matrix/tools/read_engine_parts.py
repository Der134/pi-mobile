from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/lib/engine_service.dart')
lines=p.read_text(encoding='utf8').splitlines()
for term in ['final ValueNotifier<EngineStatus>', 'class EngineGeneration', 'bool _publishes(', 'void _onExit(', 'g.exitSeen = true', 'Timer? _restartTimer', 'Future<Map<String, dynamic>> _rpc', 'class EngineScheduler']:
  print('\n---',term)
  inds=[i for i,l in enumerate(lines) if term in l]
  for i in inds:
    print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-6),min(len(lines),i+16))))
