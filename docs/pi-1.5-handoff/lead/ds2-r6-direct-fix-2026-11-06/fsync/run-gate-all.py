import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'assetgate/app'
shutil.copyfile(source/'test/runtime/foreground_resume_test.dart',target/'test/runtime/foreground_resume_test.dart')
shutil.copyfile(source/'test/runtime/fixed_engine.dart',target/'test/runtime/fixed_engine.dart')
tests=['test/runtime/engine_lifecycle_test.dart','test/runtime/foreground_resume_test.dart']
inputs=[p for p in (target/'lib').rglob('*') if p.is_file()] + [p for p in (target/'test/runtime').rglob('*') if p.is_file()]
inputs += [p for p in (target/'assets/engine').iterdir() if p.is_file()]
inputs += [target/'pubspec.yaml',target/'pubspec.lock',target/'.dart_tool/package_config.json',Path('D:/Programs/nodejs/node.exe')]
def fingerprint():
    result={}
    for p in sorted(inputs,key=str):
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
        result[str(p)]=h.hexdigest()
    return result
before=fingerprint()
(out/'GATE-INPUTS-BEFORE.json').write_text(json.dumps(before,indent=2),encoding='utf-8')
commands={'analyze':['F:/flutter-sdk/bin/dart.bat','analyze','lib',*tests],
          'all':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub',*tests]}
results={}
for name,cmd in commands.items():
    p=subprocess.run(cmd,cwd=target,capture_output=True)
    (out/f'gate-final-{name}.stdout.log').write_bytes(p.stdout)
    (out/f'gate-final-{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'argv':cmd,'exit':p.returncode}
    if p.returncode: break
files=['lib/engine_service.dart','lib/engine_runtime_deps.dart','lib/ui/engine_page.dart',*tests]
results['sha256']={name:hashlib.sha256((target/name).read_bytes()).hexdigest() for name in files}
after=fingerprint()
(out/'GATE-INPUTS-AFTER.json').write_text(json.dumps(after,indent=2),encoding='utf-8')
results['input_files']=len(before)
results['input_hashes_unchanged']=before==after
(out/'GATE-FINAL.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
sys.exit(0 if len([n for n in ('analyze','all') if n in results and results[n]['exit']==0])==2 and before==after else 1)
