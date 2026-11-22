from pathlib import Path
import hashlib
import json
import shutil
import tarfile
import tempfile

out = Path(__file__).resolve().parent
root_out = out.parent
root = Path(json.loads((root_out / 'TEMP.json').read_text())['root'])
source = root / 'engine/pi-apk'
work = Path(tempfile.mkdtemp(prefix='pipocket-bundle-closeout-20261106-'))
engine = work / 'pi-apk'
shutil.copytree(source, engine)
archive = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/archives/pi-official.tgz')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(archive) == '1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3'
prefix = 'pi-f9a26365568127461c47a07a37dcb42c140a3ac5/'
with tarfile.open(archive) as tar:
    official = tar.extractfile(prefix + 'scripts/build-coding-agent-bundle.mjs').read()
    oauth_source = tar.extractfile(prefix + 'packages/ai/src/auth/oauth/load.ts').read()
    root_package = json.loads(tar.extractfile(prefix + 'package.json').read())
(out / 'official-build-coding-agent-bundle.mjs').write_bytes(official)
(out / 'official-oauth-load.ts').write_bytes(oauth_source)
script = official.decode()
replacements = {
    'import { build } from "esbuild";': 'import { createRequire } from "node:module";\nconst { build } = createRequire(import.meta.url)(process.argv[3]);',
    'const repoRoot = resolve(scriptDir, "..");': 'const repoRoot = resolve(process.argv[2]);',
    'const codingAgentDir = join(repoRoot, "packages", "coding-agent");': 'const codingAgentDir = repoRoot;',
    'const aiDistDir = join(repoRoot, "packages", "ai", "dist");': 'const aiDistDir = join(repoRoot, "node_modules", "@earendil-works", "pi-ai", "dist");',
    '"packages/ai/dist/api/bedrock-converse-stream.lazy.js"': '"node_modules/@earendil-works/pi-ai/dist/api/bedrock-converse-stream.lazy.js"',
    '"packages/ai/dist/auth/oauth/load.js"': '"node_modules/@earendil-works/pi-ai/dist/auth/oauth/load.js"',
    '"packages/coding-agent/dist/utils/image-resize.js"': '"dist/utils/image-resize.js"',
    '"packages/coding-agent/dist/config.js"': '"dist/config.js"',
    'readFileSync(join(repoRoot, "packages", "ai", "src", "auth", "oauth", "load.ts"), "utf8")': 'readFileSync(join(scriptDir, "official-oauth-load.ts"), "utf8")',
    'validateExternalImports(metafiles);': 'validateExternalImports(metafiles);\nwriteFileSync(join(scriptDir, "BUILD-METAFILES.json"), JSON.stringify(metafiles, null, 2));',
}
for before, after in replacements.items():
    assert script.count(before) == 1, before
    script = script.replace(before, after)
(out / 'build-current-runtime-bundle.mjs').write_text(script, encoding='utf8', newline='\n')
meta = {'root': str(work), 'engine': str(engine), 'sourceEngine': str(source), 'owner': 'bundle_runtime_closeout self-created TEMP only'}
(out / 'TEMP.json').write_text(json.dumps(meta, indent=2), encoding='utf8')
inputs = {
    'sourceArchive': {'path': str(archive), 'sha256': sha(archive)},
    'officialCommit': 'f9a26365568127461c47a07a37dcb42c140a3ac5',
    'officialBuildScriptSha256': hashlib.sha256(official).hexdigest(),
    'officialRootEsbuildVersion': root_package.get('devDependencies', {}).get('esbuild'),
    'adaptations': replacements,
    'runtimeFilesBefore': {str(p.relative_to(engine)).replace('\\', '/'): sha(p) for p in sorted(engine.rglob('*')) if p.is_file()},
}
(out / 'INPUTS.json').write_text(json.dumps(inputs, indent=2), encoding='utf8')
print(json.dumps({'temp': meta, 'copiedFiles': len(inputs['runtimeFilesBefore'])}))
