import difflib
import hashlib
from pathlib import Path
import subprocess

out=Path(__file__).resolve().parent
task=Path((out/'temp-path.txt').read_text(encoding='utf-8').strip())
source=(task/'lens-lsp-recovery-diagnostic.js').read_text(encoding='utf-8')
old='''    widgetDispositionReconciler?.(cwd, target, disposition);
    emitMarkTelemetry(cwd, target, disposition, anchor, reason, existing, identity);
    return anchor;'''
new='''    widgetDispositionReconciler?.(cwd, target, disposition);
    emitMarkTelemetry(cwd, target, disposition, anchor, reason, existing, identity);
    c2Trace("defer-state", {cwd, anchor, present: deferredAnchorsFor(cwd)?.has(anchor) === true});
    return anchor;'''
old2='''  commitDisposition(cwd, anchor, entry);
  widgetDispositionReconciler?.(cwd, target, disposition);'''
new2='''  commitDisposition(cwd, anchor, entry);
  c2Trace("persistent-disposition", {cwd, anchor, disposition: readState(cwd).dispositions?.[anchor]?.disposition});
  widgetDispositionReconciler?.(cwd, target, disposition);'''
if source.count(old)!=1 or source.count(old2)!=1: raise RuntimeError('unexpected mark source')
modified=source.replace(old,new).replace(old2,new2)
(out/'mark-diagnostic-only.patch').write_text(''.join(difflib.unified_diff(source.splitlines(keepends=True),modified.splitlines(keepends=True),fromfile='a/dist/index.js',tofile='b/dist/index.js')),encoding='utf-8',newline='')
p=task/'lens-mark-diagnostic.js'
p.write_text(modified,encoding='utf-8',newline='')
check=subprocess.run([r'D:\Programs\nodejs\node.exe','--check',str(p)],capture_output=True)
(out/'mark-diagnostic-syntax.stderr').write_bytes(check.stderr)
print('syntax',check.returncode,'sha256',hashlib.sha256(p.read_bytes()).hexdigest())
if check.returncode: raise SystemExit(check.returncode)
