import pathlib,shutil,hashlib,json
out=pathlib.Path(__file__).parent;hand=out.parent;root=hand.parent.parent
inputs={
 'lead/C1-R2-review/REVIEW.md':hand/'lead/C1-R2-review/REVIEW.md',
 'C1-R2/C3-INTERFACE.md':hand/'C1-R2/C3-INTERFACE.md',
 'C1-R2/PATCHES.json':hand/'C1-R2/PATCHES.json',
 'C1-R2/REPRO.md':hand/'C1-R2/REPRO.md',
 'C1-R2/SHA256.json':hand/'C1-R2/SHA256.json',
 'C1/SHA256.json':hand/'C1/SHA256.json',
 'C2-R4/c3-interface.json':hand/'C2-R4/c3-interface.json',
 'C2-R4/REPORT.md':hand/'C2-R4/REPORT.md',
 'C3-R2 candidate archive':hand/'C3-R2/local-continuation/candidate-source.zip',
 'startup-candidate.patch':hand/'lead/W4-followup/startup-candidate.patch',
 'startup-retry-experimental.patch':hand/'C3-R2/local-continuation/startup-retry-experimental.patch',
 'C3/status-tests.patch':hand/'C3/status-tests.patch',
 'C1-R2/patches/C1-v1-stable-partial-tool-results.patch':hand/'C1-R2/patches/C1-v1-stable-partial-tool-results.patch',
 'C1-R2/patches/replay-input-guard.patch':hand/'C1-R2/patches/replay-input-guard.patch',
 'C1-R2/patches/C1-R2-chat-reducer.patch':hand/'C1-R2/patches/C1-R2-chat-reducer.patch',
 'C1-R2/patches/C1-R2-tests.patch':hand/'C1-R2/patches/C1-R2-tests.patch',
}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
rows=[{'label':k,'path':str(p),'sha256':sha(p),'bytes':p.stat().st_size} for k,p in inputs.items()]
(out/'input-hashes.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding='utf8')
patches=out/'patches';patches.mkdir(exist_ok=False)
for label in ('C1-R2/patches/C1-R2-chat-reducer.patch','C1-R2/patches/C1-R2-tests.patch','startup-candidate.patch','startup-retry-experimental.patch'):
 source=inputs[label];dst=patches/source.name;shutil.copyfile(source,dst)
 if sha(source)!=sha(dst):raise RuntimeError('patch copy mismatch')
print('input files',len(rows),'patches',len(list(patches.iterdir())))
