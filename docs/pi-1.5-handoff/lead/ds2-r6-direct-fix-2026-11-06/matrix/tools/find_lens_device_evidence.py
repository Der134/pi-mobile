from pathlib import Path
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
for p in root.iterdir():
 if p.is_file() and any(x in p.name.lower() for x in ('lens','package','spawn','load','config')):
  print(p.name,p.stat().st_size)
