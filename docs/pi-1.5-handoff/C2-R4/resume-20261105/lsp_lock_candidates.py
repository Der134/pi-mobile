import json,re
from pathlib import Path
out=Path(__file__).resolve().parent
names=set(json.loads((out.parent/'lsp-bundled-sources.json').read_text(encoding='utf-8'))['bundled_package_source_count'])
raw=(out/'lsp-source-yarn.lock').read_text(encoding='utf-8')
blocks=re.split(r'(?m)^(?=\S[^\n]*:\s*$)',raw)
rows=[]
for block in blocks:
 lines=block.splitlines()
 if not lines:continue
 header=lines[0]
 matching=[name for name in names if re.search(r'(?:^|[ ,\"])'+re.escape(name)+r'@',header)]
 if not matching:continue
 def find(pattern):
  m=re.search(pattern,block,re.M);return m.group(1) if m else None
 for name in matching:
  rows.append({'name':name,'header':header,'version':find(r'^  version "([^"]+)"'),'resolved':find(r'^  resolved "([^"]+)"'),'integrity':find(r'^  integrity (\S+)')})
(out/'lsp-lock-candidates.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
