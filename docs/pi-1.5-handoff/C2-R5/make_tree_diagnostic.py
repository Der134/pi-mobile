import difflib
import hashlib
from pathlib import Path
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
source = task / 'lens-check/dist/index.js'
original = source.read_text(encoding='utf-8')
old = '''function loadWebTreeSitter() {
  try {
    const entry = _require2.resolve("web-tree-sitter");
    return import(pathToFileURL2(entry).href);
  } catch {
    return import("web-tree-sitter");
  }
}'''
new = '''function loadWebTreeSitter() {
  c2Trace("load-module", {url: import.meta.url});
  try {
    const entry = _require2.resolve("web-tree-sitter");
    c2Trace("resolved-module", {entry});
    return import(pathToFileURL2(entry).href).catch((err) => { c2Trace("evaluate-module-error", {error: String(err), stack: err?.stack}); throw err; });
  } catch (err) {
    c2Trace("resolve-module-error", {error: String(err), stack: err?.stack});
    return import("web-tree-sitter").catch((failure) => { c2Trace("fallback-module-error", {error: String(failure), stack: failure?.stack}); throw failure; });
  }
}'''
if original.count(old) != 1: raise RuntimeError('loader changed')
prefix = '''import { appendFileSync as c2Append } from "node:fs";
function c2Trace(stage, data) { c2Append("/data/data/com.pipocket.pipoc.debug/files/c2r5-probe/lens-tree-trace.jsonl", JSON.stringify({stage, ...data}) + "\\n"); }
'''
modified = prefix + original.replace(old, new)
for a, b in [
    ('            const anyMod = mod;\n            const ParserClass =', '            c2Trace("module-exports", {exports: Object.keys(mod)});\n            const anyMod = mod;\n            const ParserClass ='),
    ('            const wasmPath = this.resolveWebTreeSitterAsset("tree-sitter.wasm");', '            const wasmPath = this.resolveWebTreeSitterAsset("tree-sitter.wasm");\n            c2Trace("resolve-wasm", {wasmPath});'),
    ('            this.initialized = true;\n            return true;', '            c2Trace("parser-init-success", {});\n            this.initialized = true;\n            return true;'),
    ('            this.reportWasmAbort(err);\n            this.dbg(`Init error: ${err}`);', '            c2Trace("parser-init-error", {error: String(err), stack: err?.stack});\n            this.reportWasmAbort(err);\n            this.dbg(`Init error: ${err}`);'),
    ('        this.dbg(`Grammar path: ${grammarPath}, exists: ${grammarPath && fs72.existsSync(grammarPath)}`);', '        c2Trace("resolve-grammar", {grammarFile, grammarPath});\n        this.dbg(`Grammar path: ${grammarPath}, exists: ${grammarPath && fs72.existsSync(grammarPath)}`);'),
    ('          this.dbg(`Language load error: ${err}`);', '          c2Trace("grammar-load-error", {error: String(err), stack: err?.stack});\n          this.dbg(`Language load error: ${err}`);'),
]:
    if modified.count(a) != 1: raise RuntimeError('diagnostic needle count: ' + a[:70])
    modified = modified.replace(a, b)
patch = ''.join(difflib.unified_diff(original.splitlines(keepends=True), modified.splitlines(keepends=True), fromfile='a/dist/index.js', tofile='b/dist/index.js'))
(out / 'tree-diagnostic-only.patch').write_text(patch, encoding='utf-8', newline='')
candidate = task / 'lens-tree-diagnostic.js'
candidate.write_text(modified, encoding='utf-8', newline='')
p = subprocess.run([r'D:\Programs\nodejs\node.exe', '--check', str(candidate)], capture_output=True)
(out / 'tree-diagnostic-syntax.stdout').write_bytes(p.stdout)
(out / 'tree-diagnostic-syntax.stderr').write_bytes(p.stderr)
print('syntax', p.returncode, 'sha256', hashlib.sha256(candidate.read_bytes()).hexdigest())
if p.returncode: raise SystemExit(p.returncode)
