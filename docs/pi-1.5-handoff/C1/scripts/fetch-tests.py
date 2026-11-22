from run import *
import urllib.request
base='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/'
for name in ['bedrock-strict-tool-fallback.test.ts','github-copilot-request-size-overflow.test.ts']:
 url=base+'packages/ai/test/'+name
 try:
  data=urllib.request.urlopen(url,timeout=30).read();p=OUT/'upstream'/name;p.parent.mkdir(exist_ok=True);p.write_bytes(data);save('upstream/'+name+'.source.json',{'url':url,'sha256':digest(p),'bytes':len(data),'exitCode':0});print(name,len(data))
 except Exception as e:save('upstream/'+name+'.source.json',{'url':url,'error':str(e),'exitCode':1});print(str(e))
