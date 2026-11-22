import difflib
import hashlib
from pathlib import Path
import subprocess

out = Path(__file__).resolve().parent
task = Path((out / 'temp-path.txt').read_text(encoding='utf-8').strip())
source = (task / 'lens-realpath-diagnostic.js').read_text(encoding='utf-8')
modified = source
for old, new in [
    ('  state9.connection.onNotification("textDocument/publishDiagnostics", (params) => {\n    const publishReceivedAt = Date.now();', '  state9.connection.onNotification("textDocument/publishDiagnostics", (params) => {\n    c2Trace("lsp-publish", {at: Date.now(), serverId: state9.serverId, uri: params.uri, version: params.version, codes: (params.diagnostics || []).map((d) => d.code)});\n    const publishReceivedAt = Date.now();'),
    ('  const openSent = await sendFenced(state9, normalizedPath, uri, "textDocument/didOpen", { textDocument: { uri, languageId, version: 0, text: content } });', '  c2Trace("lsp-didOpen", {at: Date.now(), serverId: state9.serverId, uri, filePath, languageId, version: 0});\n  const openSent = await sendFenced(state9, normalizedPath, uri, "textDocument/didOpen", { textDocument: { uri, languageId, version: 0, text: content } });'),
    ('        const androidManagedLsp = process.platform === "android" && lspPath === path53.join(TOOLS_DIR, "node_modules", ".bin", "typescript-language-server");', '        c2Trace("lsp-launch", {at: Date.now(), root, lspPath, tsserverPath, node: process.execPath});\n        const androidManagedLsp = process.platform === "android" && lspPath === path53.join(TOOLS_DIR, "node_modules", ".bin", "typescript-language-server");')
]:
    if modified.count(old) != 1: raise RuntimeError('unexpected source: ' + old[:70])
    modified = modified.replace(old,new)
(out / 'lsp-diagnostic-only.patch').write_text(''.join(difflib.unified_diff(source.splitlines(keepends=True), modified.splitlines(keepends=True), fromfile='a/dist/index.js', tofile='b/dist/index.js')), encoding='utf-8', newline='')
p = task / 'lens-lsp-diagnostic.js'
p.write_text(modified, encoding='utf-8', newline='')
check = subprocess.run([r'D:\Programs\nodejs\node.exe','--check',str(p)], capture_output=True)
(out / 'lsp-diagnostic-syntax.stderr').write_bytes(check.stderr)
print('syntax', check.returncode, 'sha256', hashlib.sha256(p.read_bytes()).hexdigest())
if check.returncode: raise SystemExit(check.returncode)
