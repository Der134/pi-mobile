from run import *
base=ROOT/'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/data'
selected={}
for provider in ['openrouter','opencode','opencode-go','kimi-coding','moonshotai','anthropic','typesafe','cloudflare-workers-ai']:
 data=json.loads((base/(provider+'.json')).read_text());rows=[r for group in data.values() for r in group.values()];selected[provider]={}
 for api in data:
  options=[r for r in rows if r['api']==api];selected[provider][api]=[{'id':r['id'],'input':r['input'],'compat':r.get('compat'),'baseUrl':r['baseUrl'],'cost':r['cost']} for r in options[:3]]
save('PROTOCOL-MODEL-SELECTION.json',selected)
for p,g in selected.items():print(p,{a:[v['id'] for v in rs] for a,rs in g.items()})
