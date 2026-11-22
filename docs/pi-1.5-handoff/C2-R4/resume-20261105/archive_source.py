import hashlib,json,shutil,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=task/'ast-grep'
arc=out/'ast-grep-0.51.0-source.tar'
p=subprocess.run(['git','archive','--format=tar','--output='+str(arc),'HEAD'],cwd=src,capture_output=True)
(out/'source-archive.stderr').write_bytes(p.stderr)
(out/'source-archive.stdout').write_bytes(p.stdout)
if p.returncode: raise SystemExit('git archive failed')
for a,b in [(src/'Cargo.lock',out/'Cargo.lock'),(src/'Cargo.toml',out/'Cargo.toml'),(src/'LICENSE',out/'ast-grep-LICENSE')]:
 shutil.copyfile(a,b)
files=[arc,out/'Cargo.lock',out/'Cargo.toml',out/'ast-grep-LICENSE']
records=[{'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for p in files]
(out/'source-archive.json').write_text(json.dumps({'cwd':str(src),'argv':['git','archive','--format=tar','HEAD'],'exit':p.returncode,'files':records},indent=2),encoding='utf-8')
print(json.dumps(records,indent=2))
