import json, pathlib, tempfile, shutil, subprocess, hashlib, os, sys
HERE=pathlib.Path(__file__).resolve().parent
WS=HERE.parent.parent
with tempfile.TemporaryDirectory(prefix='pipocket-widget-') as tmp:
 root=pathlib.Path(tmp)
 shutil.copytree(WS/'pipocket/app/lib',root/'lib')
 engine=root/'lib/engine_service.dart'
 original=engine.read_text(encoding='utf-8')
 engine.write_text(original.replace("import 'dart:io';","import 'dart:io' hide Process;\nimport '../process_adapter.dart';"),encoding='utf-8')
 primitives=root/'lib/ui/primitives.dart'
 text=primitives.read_text(encoding='utf-8')
 assert text.count('const Spacer(),\n        ?trailing,')==1
 primitives.write_text(text.replace('const Spacer(),\n        ?trailing,','?trailing,'),encoding='utf-8')
 shutil.copyfile(HERE/'engine_setup.dart',root/'lib/engine_setup.dart')
 shutil.copyfile(WS/'_scratch/runtime-races-2026-11-03/stubs/notification_permission.dart',root/'lib/notification_permission.dart')
 for f in ['widget_test.dart','process_adapter.dart','child.dart']:
  shutil.copyfile(HERE/f,root/f)
 manifest={}
 for source in (WS/'pipocket/app/lib').rglob('*.dart'):
  rel=source.relative_to(WS/'pipocket/app/lib')
  manifest[str(rel).replace('\\','/')]={'production':hashlib.sha256(source.read_bytes()).hexdigest(),'test':hashlib.sha256((root/'lib'/rel).read_bytes()).hexdigest()}
 (HERE/'source-manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
 config=json.loads((WS/'pipocket/app/.dart_tool/package_config.json').read_text(encoding='utf-8'))
 for pkg in config['packages']:
  if pkg['name']=='pipocket':pkg['rootUri']=root.as_uri()+'/'
 (root/'.dart_tool').mkdir()
 shutil.copyfile(WS/'pipocket/app/.dart_tool/package_graph.json',root/'.dart_tool/package_graph.json')
 (root/'.dart_tool/package_config.json').write_text(json.dumps(config),encoding='utf-8')
 (root/'pubspec.yaml').write_text('name: pipocket\nenvironment:\n  sdk: ^3.13.4\ndependencies:\n  flutter:\n    sdk: flutter\ndev_dependencies:\n  flutter_test:\n    sdk: flutter\nflutter:\n  uses-material-design: true\n',encoding='utf-8')
 for case in (sys.argv[1:] or ['cross','sessions','workspace']):
  p=subprocess.run(['F:/flutter-sdk/bin/flutter.bat','--no-version-check','test','--no-pub','--timeout=30s','--reporter','expanded','--dart-define=CASE='+case,'widget_test.dart'],cwd=root,env={**os.environ,'CI':'true','FLUTTER_SUPPRESS_ANALYTICS':'true'},capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=90)
  attempt=len(list(HERE.glob(case+'-*.log')))+1
  log=p.stdout+'\nSTDERR\n'+p.stderr
  (HERE/f'{case}-{attempt}.log').write_text(log,encoding='utf-8')
  print(log[-10000:],flush=True);print('EXIT',p.returncode,flush=True)
  if p.returncode:raise SystemExit(p.returncode)
print('TEMP_CLEANED')
