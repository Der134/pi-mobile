import json
from pathlib import Path
import shutil
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'entry-analyze-r2/app'
shutil.copytree(source/'assets',target/'assets',dirs_exist_ok=True)
(target/'test/runtime').mkdir(parents=True,exist_ok=True)
shutil.copyfile(source/'.dart_tool/package_graph.json',target/'.dart_tool/package_graph.json')
for name in ['engine_lifecycle_test.dart','settings_override.dart']:
    shutil.copyfile(source/'test/runtime'/name,target/'test/runtime'/name)
test=target/'test/runtime/engine_lifecycle_test.dart'
text=test.read_text(encoding='utf-8')
anchor="  test('marker_failure_does_not_roll_back_running', () async {"
assert text.count(anchor)==1
probe="""  test('install_entry_runs_while_engine_running', () async {
    await f.service.start();
    final page = EngineViewModel(service: f.service);
    try {
      expect(f.service.isRunning, isTrue);
      final operation = page.installAssets();
      expect(page.installing, isTrue);
      await operation;
      expect(page.installMsg, contains('失败:'));
    } finally { page.dispose(); }
  });

"""
test.write_text(text.replace(anchor,probe+anchor),encoding='utf-8')
cmd=['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub','test/runtime/engine_lifecycle_test.dart','--plain-name','install_entry_runs_while_engine_running']
p=subprocess.run(cmd,cwd=target,capture_output=True)
(out/'install-guard.stdout.log').write_bytes(p.stdout)
(out/'install-guard.stderr.log').write_bytes(p.stderr)
(out/'INSTALL-GUARD.json').write_text(json.dumps({'argv':cmd,'cwd':str(target),'exit':p.returncode,'limitation':'controlled running process; platform support path unavailable so install attempt fails before asset replacement'},indent=2),encoding='utf-8')
print('install guard test exit',p.returncode)
sys.exit(p.returncode)
