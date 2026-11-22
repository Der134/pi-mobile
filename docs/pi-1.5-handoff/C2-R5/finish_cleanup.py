import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

out = Path(__file__).resolve().parent
state = json.loads((out/'avd-run.json').read_text(encoding='utf8'))
root = Path((out/'temp-path.txt').read_text(encoding='utf8').strip()).resolve()
if root != Path(state['cwd']).resolve() or root.parent != Path(tempfile.gettempdir()).resolve() or not root.name.startswith('pipocket-c2-r5-') or root.is_symlink(): raise RuntimeError('temporary root identity mismatch')
adb = r'D:\Android\sdk\platform-tools\adb.exe'
p = subprocess.run([adb,'devices','-l'],capture_output=True,timeout=20)
if p.returncode or state['serial'].encode() in p.stdout: raise RuntimeError('own emulator still listed')
(out/'cleanup-final-devices.stdout').write_bytes(p.stdout)
source = out/'avd.stdout'
compressed = out/'avd.stdout.gz'
def digest(stream):
    h=hashlib.sha256()
    while data := stream.read(1024*1024): h.update(data)
    return h.hexdigest()
with source.open('rb') as a, gzip.open(compressed,'rb') as b: original, restored = digest(a), digest(b)
if original != restored: raise RuntimeError('raw log changed since compression')
source.unlink()
shutil.rmtree(root)
result = {'serial':state['serial'],'package_absent_evidence':'cleanup-package-check.stdout','own_node_absent_evidence':'cleanup-final-processes.stdout','emulator_absent':True,'temporary_root':str(root),'temporary_root_absent':not root.exists(),'original_log_sha256':original,'gzip_readback_sha256':restored,'note':'initial log removal encountered Windows sharing violation; retried after original emulator exited; no graceful child shutdown claimed'}
(out/'cleanup-result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result,indent=2))
