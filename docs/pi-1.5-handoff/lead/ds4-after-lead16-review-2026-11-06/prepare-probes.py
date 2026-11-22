from pathlib import Path
import hashlib
import json
import shutil
import tarfile

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
delivery=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16'
scenario=work/'tools/scenarios'
records=[]
for source in (delivery/'checks/fixtures').glob('*'):
    if source.suffix not in ['.mjs','.ts']:continue
    target=scenario/source.name
    shutil.copyfile(source,target)
    records.append({'source':str(source.relative_to(project)),'copy':str(target),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'unchanged':True})
for name in ['P2_six_package_load.py','P4_run_matrix.py','P8_run_ask_todo_dialogs.py','P9_config_writers.mjs','P10_schema_registry.mjs']:
    source=delivery/'checks'/name
    text=source.read_text(encoding='utf-8')
    if name.endswith('.py'):
        old='T = r"C:\\Users\\12648\\AppData\\Local\\Temp\\ds4a16-20261106-7f3a9c"'
        assert old in text
        text=text.replace(old,'T = '+repr(str(work)))
        old='CLI = os.path.join(ROOT, r"runtime\\pi-apk\\dist\\cli.js")'
        assert old in text
        text=text.replace(old,'CLI = os.path.join(ROOT, "runtime", "pi-apk", "dist", "bundle", "cli.js")')
        old='r"F:\\workspace\\pi-mobile\\docs\\pi-1.5-handoff\\deepseek-workers\\DS4-after-lead16'+('"' if name.startswith('P2') else '\\checks"')
        assert old in text
        text=text.replace(old,repr(str(out if name.startswith('P2') else out/'checks')))
    else:
        old='const T = "C:\\\\Users\\\\12648\\\\AppData\\\\Local\\\\Temp\\\\ds4a16-20261106-7f3a9c";'
        assert old in text
        text=text.replace(old,'const T = '+json.dumps(str(work))+';')
        if name.startswith('P9'):
            text=text.replace('"pi-apk", "dist", "cli.js"','"pi-apk", "dist", "bundle", "cli.js"')
            old='"F:\\\\workspace\\\\pi-mobile\\\\docs\\\\pi-1.5-handoff\\\\deepseek-workers\\\\DS4-after-lead16\\\\checks"'
            assert old in text
            text=text.replace(old,json.dumps(str(out/'checks')))
        else:
            old='const OUT = path.join(W, "deepseek-workers", "DS4-after-lead16", "checks");'
            assert old in text
            text=text.replace(old,'const OUT = '+json.dumps(str(out/'checks'))+';')
            text=text.replace('const FIX = path.join(OUT, "fixtures", "schema-registry");','const FIX = '+json.dumps(str(delivery/'checks/fixtures/schema-registry'))+';')
    target=work/'tools'/name
    target.write_text(text,encoding='utf-8')
    (out/'adapted').mkdir(exist_ok=True)
    shutil.copyfile(target,out/'adapted'/name)
    records.append({'source':str(source.relative_to(project)),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'adapted':str(target),'adaptedSha256':hashlib.sha256(target.read_bytes()).hexdigest(),'changes':'Owned TEMP/output only; actual dist/bundle/cli.js path instead of unbundled CLI; all checks/expected intact'})
shutil.copyfile(delivery/'checks/fixtures/six-probe.ts',work/'tools/six-probe.ts')
original=project/'docs/pi-1.5-handoff/C3/fixed-npm.tgz'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5'
finalpkg=work/'root/runtime/npm/pipocket-extensions/node_modules/pi-powerline-footer'
redpkg=work/'tools/powerline-original'
shutil.copytree(finalpkg,redpkg)
with tarfile.open(original) as t:
    member=t.getmember('npm/node_modules/pi-powerline-footer/index.ts')
    data=t.extractfile(member).read()
    (redpkg/'index.ts').write_bytes(data)
(out/'checks').mkdir(exist_ok=True)
(out/'ADAPTATIONS.json').write_text(json.dumps({'records':records,'redIndexSha256':hashlib.sha256(data).hexdigest(),'redControl':'Same full package tree except original index.ts bytes; no changed assertions; import/registration failure is not an accepted functional red'},indent=2),encoding='utf-8')
(out/'CLI-IDENTITY.json').write_text(json.dumps({'packageBin':json.loads((work/'root/runtime/pi-apk/package.json').read_text(encoding='utf-8'))['bin'],'unbundledSha256':hashlib.sha256((work/'root/runtime/pi-apk/dist/cli.js').read_bytes()).hexdigest(),'bundledSha256':hashlib.sha256((work/'root/runtime/pi-apk/dist/bundle/cli.js').read_bytes()).hexdigest(),'ds4OriginalUsed':'dist/cli.js','leaderReplayUses':'dist/bundle/cli.js'},indent=2),encoding='utf-8')
print(json.dumps({'adapted':5,'scenarioCopies':len(records)-5,'redIndexSha256':hashlib.sha256(data).hexdigest()}))
