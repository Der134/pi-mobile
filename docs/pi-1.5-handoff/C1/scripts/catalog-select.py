from run import *
p=ROOT/'engine150/pi-apk/node_modules/@earendil-works/pi-ai/dist/providers/data/openai.json';j=json.loads(p.read_text());print([(m['id'],m.get('compat')) for group in j.values() for m in group.values() if m.get('compat',{}).get('supportsAdditionalTools')][:8])
