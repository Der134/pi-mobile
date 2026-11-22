from run import *
import urllib.request
for f in ['openai-chatgpt-oauth.test.ts','openai-codex-oauth.test.ts','retry.test.ts']:
 u='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/packages/ai/test/'+f
 p=OUT/'upstream'/f
 if not p.exists():p.write_bytes(urllib.request.urlopen(u,timeout=60).read())
 save('upstream/'+f+'.source.json',{'url':u,'sha256':digest(p)})
