from pathlib import Path
import hashlib
fixture=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture/matrix-faux.ts')
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
files=[fixture]+list((root/'heartbeat-diagnostic').glob('*.ts'))
for p in files:
 print('\nFILE',p,'SHA',hashlib.sha256(p.read_bytes()).hexdigest())
 lines=p.read_text(encoding='utf8').splitlines()
 for i,line in enumerate(lines):
  if any(t in line for t in ['pi.on(', 'setTimeout(', 'setInterval(', 'sendMessage(', 'setModel(', 'registerProvider(', 'activate_tools', 'agent_end', 'session_start', 'heartbeat', 'fixture_final', 'phase_end']):
   print('\n'.join(f'{j+1}: {lines[j]}' for j in range(max(0,i-2),min(len(lines),i+8))))
