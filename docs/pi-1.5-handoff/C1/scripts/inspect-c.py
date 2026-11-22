from run import *
for p in [OUT/'c-v3/codemode.server.jsonl',OUT/'c-v3/cancel-codemode.json']:
 s=p.read_text(encoding='utf-8');print(p.name);print(s[:7500])
print('sizes',sum(p.stat().st_size for p in OUT.rglob('*') if p.is_file()),sum(p.stat().st_size for p in (ROOT/'runtime/agent/npm').rglob('*') if p.is_file()))
