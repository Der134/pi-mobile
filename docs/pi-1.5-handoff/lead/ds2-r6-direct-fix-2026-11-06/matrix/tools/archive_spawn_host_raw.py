from pathlib import Path
import json,hashlib,shutil
base=Path('D:/PiAndroidTemp/workspaces').resolve()
folder=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/matrix/spawn-preload')
out={}
for suffix,meta in [('v1','HOST-TEST.json'),('v2','HOST-TEST-v2.json')]:
 r=json.loads((folder/meta).read_text(encoding='utf8'))
 root=Path(r['taskRoot']).resolve()
 assert root.parent==base and root.name.startswith('spawn-preload-host-') and root.is_dir()
 files=list(root.glob('spawn-*.jsonl'));assert len(files)==1
 b=files[0].read_bytes();text=b.decode('utf8');assert 'sk-FAKE-' not in text and str(root) not in text and 'probe-ok' not in text
 target=folder/f'host-{suffix}-raw.jsonl';assert not target.exists();target.write_bytes(b)
 assert target.read_bytes()==b
 out[suffix]={'root':str(root),'raw':target.name,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
manifest=folder/'HOST-RAW-VERIFY.json';assert not manifest.exists();manifest.write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
print(json.dumps(out,indent=2))
