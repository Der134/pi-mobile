import json
from pathlib import Path
import shutil
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'entry-analyze-r2/app'
target.mkdir(parents=True,exist_ok=False)
shutil.copytree(source/'lib',target/'lib')
for name in ['pubspec.yaml','pubspec.lock','analysis_options.yaml']:
    shutil.copyfile(source/name,target/name)
(target/'.dart_tool').mkdir()
shutil.copyfile(source/'.dart_tool/package_config.json',target/'.dart_tool/package_config.json')
shutil.copyfile(out/'entry-fix-r2.dart',target/'lib/engine_asset_transaction.dart')
cmd=['F:/flutter-sdk/bin/dart.bat','analyze','lib']
p=subprocess.run(cmd,cwd=target,capture_output=True)
(out/'analyze-r2.stdout.log').write_bytes(p.stdout)
(out/'analyze-r2.stderr.log').write_bytes(p.stderr)
(out/'ANALYZE-R2.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'cwd':str(target)},indent=2),encoding='utf-8')
print('analyze r2 exit',p.returncode)
sys.exit(p.returncode)
