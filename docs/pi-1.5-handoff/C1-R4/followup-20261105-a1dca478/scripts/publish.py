from init import *
target=handoff/'C1-R4/followup-20261105-a1dca478';assert not target.exists()
for p in root.iterdir():
 if p.is_file() and p.suffix in ['.py','.mjs']:shutil.copyfile(p,out/'scripts'/p.name)
rows=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256.json'];save('SHA256.json',rows)
p=run('verify-before-publish',[sys.executable,'-X','utf8',root/'verify.py',out],root);assert p.returncode==0
# Include the completed verification log, then verify the copied deliverable itself.
rows=[{'path':p.relative_to(out).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256.json'];save('SHA256.json',rows)
shutil.copytree(out,target)
p=subprocess.run([sys.executable,'-X','utf8',target/'scripts/verify.py',target],cwd=shared,capture_output=True);assert p.returncode==0,p.stderr.decode(errors='replace');print(p.stdout.decode())
