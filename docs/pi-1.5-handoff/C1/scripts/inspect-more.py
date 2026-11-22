from run import *
t=json.loads((OUT/'upstream/tree.json').read_text(encoding='utf-8'))
for x in t['tree']:
 p=x['path']
 if p.startswith('packages/ai/test/') and any(s in p for s in ['vertex','oauth','quota','business','retry']): print(p)
print((OUT/'logs/f-v2.stdout').read_text());print((OUT/'logs/f-v2.stderr').read_text())
