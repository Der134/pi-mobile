from pathlib import Path
import datetime
root=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
for p in sorted(root.glob('lens-v6*'),key=lambda x:x.stat().st_mtime):
 print(p.name,'dir' if p.is_dir() else p.stat().st_size)
 if p.is_dir():
  for q in sorted((x for x in p.iterdir() if x.is_file()),key=lambda x:x.stat().st_mtime)[-12:]: print(' ',q.name,q.stat().st_size)
