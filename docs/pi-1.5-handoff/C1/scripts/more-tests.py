from run import *
import urllib.request
names=['openai-responses-empty-tool-result.test.ts','openai-responses-foreign-toolcall-id.test.ts','google-shared-convert-tools.test.ts','transcript-tool-changes.test.ts','openai-completions-empty-tools.test.ts','classifier-models.test.ts','google-vertex-api-key-resolution.test.ts']
for name in names:
 url='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/test/'+name
 data=urllib.request.urlopen(url,timeout=30).read();p=OUT/'upstream'/name;p.write_bytes(data);save('upstream/'+name+'.source.json',{'url':url,'sha256':digest(p),'bytes':len(data)})
 print(name,len(data))
