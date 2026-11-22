import tarfile
from pathlib import Path
archive=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz')
with tarfile.open(archive) as t:
 for suffix in ['packages/schema/README.md','packages/ai/src/utils/diagnostics.ts','packages/ai/src/api/pi-messages.ts']:
  m=next(x for x in t.getmembers() if x.name.endswith('/'+suffix));s=t.extractfile(m).read().decode();print('\nSOURCE '+suffix)
  lines=s.splitlines()
  if suffix.endswith('pi-messages.ts'):
   picked=set()
   for i,line in enumerate(lines):
    if any(x in line for x in ['PiMessagesResponseError','recordDiagnostic','response_failure','body.slice','body:','message:']):picked.update(range(max(0,i-6),min(len(lines),i+14)))
   print('\n'.join(str(i+1)+': '+lines[i] for i in sorted(picked)))
  else:print('\n'.join(str(i+1)+': '+line for i,line in enumerate(lines)))
