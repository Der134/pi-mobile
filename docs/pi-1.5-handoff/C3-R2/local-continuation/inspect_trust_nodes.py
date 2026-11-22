import pathlib,json
p=pathlib.Path(__file__).parent/'phone-case-followup'/'wait-labels.json'
for row in json.loads(p.read_text(encoding='utf8')):
 for node in row['nodes']:
  if '是我放的' in str(node):print(json.dumps(node,ensure_ascii=False));raise SystemExit
