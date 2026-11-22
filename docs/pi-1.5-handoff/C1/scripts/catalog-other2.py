from run import *
b=ROOT/'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/data'
for n in ['anthropic','moonshotai','opencode']:
 j=json.loads((b/(n+'.json')).read_text());ms=[m for g in j.values() for m in g.values()];print(n,[(m['id'],m['api']) for m in ms if ('fable' in m['id'] or 'k3.1' in m['id'] or 'gemini-3.8' in m['id'] or 'deepseek-v4.1' in m['id'])][:12])
