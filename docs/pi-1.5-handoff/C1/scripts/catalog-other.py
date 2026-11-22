from run import *
base=ROOT/'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/data'
for p in base.glob('*.json'):
 if p.stem in ['anthropic','kimi-coding','moonshot','opencode-go','opencode','openrouter','typesafe','cloudflare-workers-ai']:
  j=json.loads(p.read_text());m=[x for g in j.values() for x in g.values() if isinstance(x,dict)]
  print(p.stem,[(x.get('id'),x.get('api'),x.get('compat')) for x in m if 'k3.1' in x.get('id','') or (x.get('type')=='classifier') or ('fable-5-1'==x.get('id')) or ('~anthropic' in x.get('id',''))][:12])
