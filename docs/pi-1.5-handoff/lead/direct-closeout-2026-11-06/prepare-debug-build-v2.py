from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
meta = json.loads((out / 'TEMP.json').read_text())
repo, work = Path(meta['repo']), Path(meta['root'])
mirror = work / 'build-debug-v2/app'
assert mirror.is_dir()
gradle = mirror / 'android/app/build.gradle.kts'
before = gradle.read_bytes()
needle = b'applicationIdSuffix = ".debug"'
assert before.count(needle) == 1
after = before.replace(needle, b'applicationIdSuffix = ".lead.debug"')
gradle.write_bytes(after)
key_config = mirror / 'android/key.properties'
assert not key_config.exists()
key_config.write_text('keyAlias=unused-debug-build\nkeyPassword=unused-debug-build\nstoreFile=unused-release.keystore\nstorePassword=unused-debug-build\n', encoding='utf8')
(mirror / 'android/local.properties').write_text('sdk.dir=D:/Android/sdk\nflutter.sdk=F:/flutter-sdk\n', encoding='utf8')
source_rows = []
skip = {'build', '.dart_tool', '.gradle', '.gradle-home', '.gradle-home-b'}
for p in sorted(repo.rglob('*')):
    if not p.is_file(): continue
    rel = p.relative_to(repo)
    if any(part in skip or part.startswith('.gradle') for part in rel.parts) or p.name in ['key.properties', 'local.properties']: continue
    assert p.name != 'auth.json' and not p.name.endswith('.keystore')
    source_rows.append({'path': rel.as_posix(), 'bytes': p.stat().st_size, 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()})
(out / 'FINAL16/SOURCE-BEFORE-BUILD.json').write_text(json.dumps(source_rows, indent=2), encoding='utf8')
record = {'classification': 'FACT: build-only isolated debug identity overlay; formal and existing debug packages untouched', 'source': str(repo), 'mirror': str(mirror), 'package': 'com.pipocket.pipoc.lead.debug', 'debugSigning': 'Gradle standard debug signing; unused release-config placeholders are synthetic and not release credentials', 'changes': [{'path': 'app/android/app/build.gradle.kts', 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest(), 'change': 'debug applicationId suffix only'}], 'sourceFiles': len(source_rows), 'engine': json.loads((out / 'PI-V2-REPACK.json').read_text()), 'npm': json.loads((out / 'NPM-V2-REPACK.json').read_text())['sha256']}
(out / 'FINAL16/BUILD-INPUTS.json').write_text(json.dumps(record, indent=2), encoding='utf8')
print(json.dumps({'mirror': str(mirror), 'package': record['package'], 'sourceFiles': len(source_rows)}))
