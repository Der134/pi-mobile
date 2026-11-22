import hashlib,json,shutil,subprocess
from pathlib import Path
out=Path(__file__).resolve().parent
task=Path((out/'task-path.txt').read_text(encoding='utf-8').strip())
src=task/'lsp-source'
arc=out/'typescript-language-server-v5.3.0-source.tar'
p=subprocess.run(['git','archive','--format=tar','--output='+str(arc),'HEAD'],cwd=src,capture_output=True)
(out/'lsp-source-archive.stderr').write_bytes(p.stderr)
(out/'lsp-source-archive.stdout').write_bytes(p.stdout)
if p.returncode: raise SystemExit('git archive failed')
for name in ['yarn.lock','package.json','LICENSE','rollup.config.ts']:
 shutil.copyfile(src/name,out/('lsp-source-'+name))
files=[arc]+[out/('lsp-source-'+n) for n in ['yarn.lock','package.json','LICENSE','rollup.config.ts']]
rows=[{'path':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in files]
(out/'lsp-source-archive.json').write_text(json.dumps({'tag':'v5.3.0','commit':(out/'lsp-head.stdout').read_text().strip(),'archive_exit':p.returncode,'files':rows,'caveat':'npm tarball does not itself report gitHead; correspondence to tag is not yet independently proven'},indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
