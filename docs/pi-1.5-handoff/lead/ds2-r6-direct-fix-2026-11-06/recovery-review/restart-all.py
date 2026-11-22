import hashlib
import json
from pathlib import Path
import subprocess
import sys
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'restart-review/app'
files=[p for p in (root/'lib').rglob('*') if p.is_file()]+[p for p in (root/'test/runtime').rglob('*') if p.is_file()]
files += [p for p in (root/'assets/engine').iterdir() if p.is_file()]
files += [root/'pubspec.yaml',root/'pubspec.lock',root/'.dart_tool/package_config.json',Path('D:/Programs/nodejs/node.exe')]
def fp():
    d={}
    for p in files:
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        d[str(p)]=h.hexdigest()
    return d
before=fp();(out/'RESTART-INPUTS-BEFORE.json').write_text(json.dumps(before,indent=2),encoding='utf-8')
tests=['test/runtime/engine_lifecycle_test.dart','test/runtime/foreground_resume_test.dart']
commands={'analyze':['F:/flutter-sdk/bin/dart.bat','analyze','lib',*tests],
          'all':['F:/flutter-sdk/bin/flutter.bat','--suppress-analytics','test','--no-pub',*tests]}
results={}
for name,cmd in commands.items():
    p=subprocess.run(cmd,cwd=root,capture_output=True)
    (out/f'restart-all-{name}.stdout.log').write_bytes(p.stdout)
    (out/f'restart-all-{name}.stderr.log').write_bytes(p.stderr)
    results[name]={'argv':cmd,'exit':p.returncode}
    if p.returncode:break
after=fp();(out/'RESTART-INPUTS-AFTER.json').write_text(json.dumps(after,indent=2),encoding='utf-8')
results['inputs_unchanged']=before==after;results['input_count']=len(before)
(out/'RESTART-ALL.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print(json.dumps(results,indent=2))
sys.exit(0 if results.get('all',{}).get('exit')==0 and before==after else 1)
