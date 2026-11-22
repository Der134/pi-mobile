from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
repo = Path(json.loads((out / 'TEMP.json').read_text())['repo'])
p = repo / 'app/lib/engine_service.dart'
before = p.read_bytes()
text = before.decode('utf8').replace('\r\n', '\n')
start = text.index('      _cliContext() async {')
end = text.index('  /// settings.json', start)
context = text[start:end]
context = context.replace('_cliContext() async {', '_cliContext({bool includeLens = true}) async {', 1)
old = '      final lens = await startupIo.ensureLens(nativeDir);'
assert context.count(old) == 1
context = context.replace(old, '      final lens = includeLens ? await startupIo.ensureLens(nativeDir) : null;')
text = text[:start] + context + text[end:]
needle = '      File file, String? Function(String? text) change) async {\n    final ctx = await _cliContext();'
assert text.count(needle) == 1
text = text.replace(needle, '      File file, String? Function(String? text) change) async {\n    await startupIo.ensureLibs();\n    final ctx = await _cliContext(includeLens: false);')
eol = '\r\n' if b'\r\n' in before else '\n'
after = text.replace('\n', eol).encode('utf8')
p.write_bytes(after)
# The three debug-only edits were applied through apply_patch. Restore each original
# source file's line ending without changing any other text.
eol_records = []
for relative in ['app/lib/session_manager.dart', 'app/lib/chat_page.dart']:
    path = repo / relative
    raw = path.read_bytes()
    reference = out / 'debug-state-before' / relative
    prior = reference.read_bytes()
    if b'\r\n' in prior:
        path.write_bytes(raw.replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
    eol_records.append({'path': relative, 'originalCRLF': b'\r\n' in prior, 'finalLFOnlyCount': path.read_bytes().count(b'\n') - path.read_bytes().count(b'\r\n')})
(out / 'HELPER-BOOTSTRAP-CHANGE.json').write_text(json.dumps({'path': 'app/lib/engine_service.dart', 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest(), 'reason': 'Prepare native dependencies before helper launch; no lens preparation for a file-lock helper', 'eolChecks': eol_records}, indent=2), encoding='utf8')
print(json.dumps({'helperDependenciesPrepared': True, 'lensDependencyRemovedForHelper': True, 'eol': eol_records}))
