import hashlib,json,pathlib,zipfile
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
root=pathlib.Path(json.loads((out/'TYPESCRIPT-SOURCE-INDEX.json').read_text(encoding='utf8'))['root'])
index=root/'lens-index.js'; raw=index.read_bytes(); lines=raw.decode('utf8').splitlines()
sections=[('package_entry_and_version_probe',35241,35386),('status_managed_probe',35420,35449),('managed_then_external_resolution',35497,35599),('ensure_cache_and_drift',37288,37362),('tsserver_project_admission',42996,43060),('typescript_spawn',43600,43690),('lsp_launch_trust',39356,39438),('spawn_before_timeout',15171,15240),('timeout_after_spawn',15380,15420)]
snips=[{'name':n,'firstLine':a,'lastLine':b,'text':'\n'.join(lines[a-1:b])} for n,a,b in sections]
source=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
with zipfile.ZipFile(source) as z: setup=z.read('app/lib/engine_setup.dart')
r6=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6/patches/after-images')
inputs={str(index):hashlib.sha256(raw).hexdigest(), 'FINAL16/app/lib/engine_setup.dart':hashlib.sha256(setup).hexdigest(),
        'DS2-R6/engine_service.dart':hashlib.sha256((r6/'app__lib__engine_service.dart').read_bytes()).hexdigest(),
        'DS2-R6/lens_assets.dart':hashlib.sha256((r6/'app__lib__lens_assets.dart').read_bytes()).hexdigest()}
(out/'TYPESCRIPT-SOURCE-EXCERPTS.json').write_text(json.dumps({'inputs':inputs,'snippets':snips},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'sections':len(snips),'indexSha256':inputs[str(index)]}))
