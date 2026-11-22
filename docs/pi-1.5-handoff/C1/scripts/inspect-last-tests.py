from run import *
t=json.loads((OUT/'upstream/tree.json').read_text());print('\n'.join(x['path'] for x in t['tree'] if x['path'].startswith('packages/ai/test/') and any(s in x['path'] for s in ['anthropic','kimi','system-one','identity','opencode','telemetry'])))
print((OUT/'logs/logic-final.stdout').read_text(encoding='utf-8-sig')[-700:])
