import hashlib
import json
from pathlib import Path
import shutil
import subprocess

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
good=root/'assetgate/app'
bad=root/'assetgate-priority-red/app'
bad.mkdir(parents=True)
for name in ('lib','assets','test'):
    shutil.copytree(good/name,bad/name)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml'):
    shutil.copyfile(good/name,bad/name)
(bad/'.dart_tool').mkdir()
for name in ('package_config.json','package_graph.json'):
    shutil.copyfile(good/'.dart_tool'/name,bad/'.dart_tool'/name)
old=root/'assetgate-patch-check/app/lib/engine_service.dart'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='10754b96a7c379ed80e4af683bdd3ed74269e4c24ba1f2bdd8d6de1b6a30fbbc'
shutil.copyfile(old,bad/'lib/engine_service.dart')
test='asset_gate_install_must_not_preempt_real_settings_in_start'
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--plain-name',test]
results={}
for name,work in [('red',bad),('green',good)]:
    p=subprocess.run(cmd,cwd=work,capture_output=True)
    (out/f'priority-{name}.stdout.log').write_bytes(p.stdout)
    (out/f'priority-{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'exit':p.returncode,'engine_sha256':hashlib.sha256((work/'lib/engine_service.dart').read_bytes()).hexdigest(),'test_sha256':hashlib.sha256((work/'test/runtime/engine_lifecycle_test.dart').read_bytes()).hexdigest()}
assert results['red']['exit']==1 and results['green']['exit']==0
assert results['red']['test_sha256']==results['green']['test_sha256']
(out/'PRIORITY-RED-GREEN.json').write_text(json.dumps({'argv':cmd,'results':results},indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
