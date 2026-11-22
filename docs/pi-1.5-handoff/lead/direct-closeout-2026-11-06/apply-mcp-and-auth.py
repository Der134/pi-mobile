from pathlib import Path
import hashlib
import json
import subprocess

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
commands = []
for name in ['product-auth-common-lock.patch', 'tests-auth-common-lock.patch']:
    patch = out / 'DS1' / name
    for option in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *option, str(patch)]
        result = subprocess.run(argv, cwd=repo, capture_output=True)
        commands.append({'argv': argv, 'cwd': str(repo), 'exit': result.returncode, 'stderr': result.stderr.decode('utf8', errors='replace')})
        assert result.returncode == 0, result.stderr

changed = []
def edit(path, old, new):
    before = path.read_bytes()
    eol = '\r\n' if b'\r\n' in before else '\n'
    a = old.replace('\n', eol).encode('utf8'); b = new.replace('\n', eol).encode('utf8')
    assert before.count(a) == 1, str(path)
    after = before.replace(a, b)
    path.write_bytes(after)
    changed.append({'path': str(path), 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest()})

config = work / 'engine/pi-apk/dist/extensions/mcp/config.js'
edit(config, 'import { CONFIG_DIR_NAME } from "../../config.js";', 'import lockfile from "proper-lockfile";\nimport { CONFIG_DIR_NAME } from "../../config.js";')
before = config.read_bytes()
eol = '\r\n' if b'\r\n' in before else '\n'
text = before.decode('utf8')
start = text.index('function editMcpServers(path, edit) {' + eol)
end = text.index(eol + '}', start)
body_start = start + len('function editMcpServers(path, edit) {' + eol)
body = text[body_start:end]
replacement = ('function editMcpServers(path, edit) {' + eol +
    '    mkdirSync(dirname(path), { recursive: true });' + eol +
    '    const release = lockfile.lockSync(path, { realpath: false, stale: 10000 });' + eol +
    '    try {' + eol + eol.join('    ' + line for line in body.split(eol)) + eol +
    '    } finally {' + eol + '        release();' + eol + '    }')
after = (text[:start] + replacement + text[end:]).encode('utf8')
config.write_bytes(after)
changed.append({'path': str(config), 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest()})
settings = repo / 'app/lib/settings_manager.dart'
edit(settings, "    await ConfigStore.update(f, (text) => change(text ?? '{}'));", "    await ConfigStore.update(f, (text) => change(text ?? '{}'),\n        transaction: _svc.settingsTransaction);")
(out / 'MCP-AUTH-CHANGES.json').write_text(json.dumps({'commands': commands, 'files': changed, 'scope': 'App auth30s lock, App MCP transaction and actual MCP module same10s lock; existing MCP edit semantics unchanged'}, indent=2), encoding='utf8')
print(json.dumps({'authPatchSteps': len(commands), 'mcpSharedLock': True}))
