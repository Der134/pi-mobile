import datetime, difflib, hashlib, json, pathlib, shutil, subprocess, sys, zipfile

root = pathlib.Path(sys.argv[1]).resolve()
here = pathlib.Path(__file__).resolve().parent
workspace = here.parents[3]
assert workspace.name == 'pi-mobile'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
raw = here/'raw'
for source, target in [(root/'logs',raw/'powerline'),(root/'webcase/logs',raw/'web-initial'),(root/'webcase-public-fakeip/logs',raw/'web-example-allowfakeip'),(root/'webcase-public-iana/logs',raw/'web-iana'),(root/'race/logs',raw/'settings-race'),(root/'settingscase/logs',raw/'settings-files'),(root/'statecase/logs',raw/'state')]:
    shutil.copytree(source,target,dirs_exist_ok=True)
original = root/'powerline-before.ts'
current = root/'runtime/npm/node_modules/pi-powerline-footer/index.ts'
(here/'powerline-index.before.ts').write_bytes(original.read_bytes())
(here/'powerline-index.ts').write_bytes(current.read_bytes())
diff = ''.join(difflib.unified_diff(original.read_text(encoding='utf-8').splitlines(keepends=True), current.read_text(encoding='utf-8').splitlines(keepends=True),fromfile='a/npm/node_modules/pi-powerline-footer/index.ts',tofile='b/npm/node_modules/pi-powerline-footer/index.ts'))
(here/'powerline-rpc.patch').write_bytes(diff.encode('utf-8'))
checkroot = root/'patch-check'
checkfile = checkroot/'npm/node_modules/pi-powerline-footer/index.ts'
checkfile.parent.mkdir(parents=True,exist_ok=True)
checkfile.write_bytes(original.read_bytes())
checks = []
for operation in [['--check'],[]]:
    argv = ['git','-c','core.autocrlf=false','apply',*operation,str(here/'powerline-rpc.patch')]
    p = subprocess.run(argv,cwd=checkroot,capture_output=True)
    checks.append({'argv':argv,'cwd':str(checkroot),'exit':p.returncode,'stdout':p.stdout.decode('utf-8','replace'),'stderr':p.stderr.decode('utf-8','replace')})
    assert p.returncode == 0,checks[-1]
assert checkfile.read_bytes() == current.read_bytes()
checks.append({'appliedMatchesFinalSha256':sha(current)})
(here/'patch-verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
appnames = ['app/lib/settings_manager.dart','app/lib/config_store.dart','app/lib/settings_merge.dart','app/lib/extension_ui.dart','app/lib/chat_page.dart','app/lib/ui/engine_page.dart','app/lib/local_commands.dart','app/lib/resource_catalog.dart']
for name in appnames:
    dest = here/'sources/candidate'/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(root/name,dest)
packages = root/'runtime/npm/node_modules'
for package, names in {'pi-powerline-footer':['package.json','paths.ts','token-stats.ts','context-usage.ts','git-status.ts','editor-performance.ts','quote-reply.ts','queue/store.ts'], 'pi-web-access':['package.json']}.items():
    for name in names:
        dest = here/'sources/packages'/package/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(packages/package/name,dest)
inputs = ['AGENTS.md','PROJECT.md','MEMORY.md','docs/pi-1.5-handoff/lead/W4-prompts-2026-11-05/C4.md','docs/pi-1.5-handoff/W4/packages/W4-PACKAGES.md','docs/pi-1.5-handoff/W4/packages/proposals-for-app.md','docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md','docs/pi-1.5-handoff/C3-R4/final/candidate-source.zip','docs/pi-1.5-handoff/C3/fixed-npm.tgz','docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz']
(here/'INPUTS.json').write_text(json.dumps({'capturedUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{name:{'sha256':sha(workspace/name),'bytes':(workspace/name).stat().st_size} for name in inputs},'originalPowerlineIndex':sha(original),'finalPowerlineIndex':sha(current)},indent=2),encoding='utf-8')
commands = json.loads((root/'logs/final-checks/commands.json').read_text(encoding='utf-8'))
settings = json.loads((root/'settingscase/logs/result.json').read_text(encoding='utf-8'))
latest = {c['name']:c for c in commands if c['exit']==0}
latest['settings-files'] = json.loads((root/'logs/final-settings/command.json').read_text(encoding='utf-8'))
(here/'final-checks.json').write_text(json.dumps({'checks':list(latest.values()),'count':len(latest),'allLatestExitZero':all(c['exit']==0 for c in latest.values()),'sourceSha256':sha(current),'settingsHarnessFirstFailureRetained':'raw/powerline/final-checks-first/settings-files.stderr'},indent=2),encoding='utf-8')
manifest = {p.relative_to(here).as_posix():{'sha256':sha(p),'bytes':p.stat().st_size} for p in here.rglob('*') if p.is_file() and p!=here/'SHA256.json'}
(here/'SHA256.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
assert zipfile.ZipFile(here/'pi-powerline-footer-0.22.0-C4-rpc.zip').testzip() is None
print(json.dumps({'files':len(manifest),'patchVerified':True,'finalIndexSha256':sha(current),'archiveSha256':sha(here/'pi-powerline-footer-0.22.0-C4-rpc.zip')},indent=2))
