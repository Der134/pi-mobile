import difflib
import hashlib
from pathlib import Path
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
def modify(source):
    old = '              this.hooks.noteDiagnosticsPublished(serverId);'
    new = '              this.hooks.noteDiagnosticsPublished(serverId, key4);'
    old2 = '''          noteDiagnosticsPublished: (serverId) => {
            this.state.diagnosticsPublished.add(serverId);
            this.state.diagnosticsUnsupported.delete(serverId);
          }'''
    new2 = '''          noteDiagnosticsPublished: (serverId, key4) => {
            this.state.diagnosticsPublished.add(serverId);
            this.state.diagnosticsUnsupported.delete(serverId);
            if (process.platform === "android") this.state.demonstratedCold.delete(key4);
          }'''
    if source.count(old) != 1 or source.count(old2) != 1: raise RuntimeError('unexpected LSP source')
    return source.replace(old,new).replace(old2,new2)
original = (task/'lens-realpath.js').read_text(encoding='utf-8')
fixed = modify(original)
diagnostic = modify((task/'lens-lsp-diagnostic.js').read_text(encoding='utf-8'))
(out/'lens-android-lsp-cold-cache.patch').write_text(''.join(difflib.unified_diff(original.splitlines(keepends=True),fixed.splitlines(keepends=True),fromfile='a/dist/index.js',tofile='b/dist/index.js')),encoding='utf-8',newline='')
for name,content in [('lens-lsp-recovery.js',fixed),('lens-lsp-recovery-diagnostic.js',diagnostic)]:
    p=task/name
    p.write_text(content,encoding='utf-8',newline='')
    check=subprocess.run([r'D:\Programs\nodejs\node.exe','--check',str(p)],capture_output=True)
    (out/(name+'.syntax.stderr')).write_bytes(check.stderr)
    print(name,check.returncode,hashlib.sha256(p.read_bytes()).hexdigest())
    if check.returncode: raise SystemExit(check.returncode)
