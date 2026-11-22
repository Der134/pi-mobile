import json
import os
from pathlib import Path
import subprocess
import sys

out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
work=root/'negative-support'
env={'SystemRoot':os.environ.get('SystemRoot',r'C:\Windows'),'PATH':r'D:\Programs\nodejs;C:\Windows\System32','HOME':str(root),'USERPROFILE':str(root)}
cmd=['D:/Programs/nodejs/node.exe',str(work/'npm/bin/npm-cli.js'),'--version']
p=subprocess.run(cmd,cwd=root,env=env,capture_output=True)
(out/'npm-r2.stdout.log').write_bytes(p.stdout)
(out/'npm-r2.stderr.log').write_bytes(p.stderr)
(out/'NPM-R2.json').write_text(json.dumps({'argv':cmd,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace').strip()},indent=2),encoding='utf-8')
print('npm r2 exit',p.returncode, 'version',p.stdout.decode(errors='replace').strip())
sys.exit(p.returncode)
