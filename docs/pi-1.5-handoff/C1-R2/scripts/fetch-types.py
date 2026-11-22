from run import *
import urllib.request
from concurrent.futures import ThreadPoolExecutor
base='https://raw.githubusercontent.com/earendil-works/pi/f9a26365568127461c47a07a37dcb42c140a3ac5/'
files=['package.json','packages/coding-agent/src/core/extensions/pi-ai-extension-view.ts','packages/coding-agent/src/core/extensions/virtual-modules.ts','packages/agent/src/types.ts','packages/ai/src/types.ts','packages/schema/src/types.ts']
(OUT/'upstream').mkdir(exist_ok=True)
def fetch(name):
 p=OUT/'upstream'/name;p.parent.mkdir(parents=True,exist_ok=True)
 try:p.write_bytes(urllib.request.urlopen(base+name,timeout=30).read());return {'path':name,'url':base+name,'sha256':digest(p)}
 except Exception as e:return {'path':name,'url':base+name,'error':str(e)}
result=list(ThreadPoolExecutor(6).map(fetch,files));save('upstream/sources.json',result);print(result)
for pkg,version in [('typescript','7.0.2'),('@earendil-works/pi-coding-agent','1.5.0'),('@earendil-works/pi-ai','1.5.0'),('@earendil-works/pi-agent-core','1.5.0'),('@earendil-works/pi-schema','1.5.0')]:
 u='https://registry.npmjs.org/'+pkg.replace('/','%2f')+'/'+version
 try:
  data=urllib.request.urlopen(u,timeout=30).read();j=json.loads(data);name=pkg.replace('/','__').replace('@','');p=OUT/'upstream'/(name+'.metadata.json');p.write_bytes(data);t=OUT/'upstream'/(name+'.tgz');t.write_bytes(urllib.request.urlopen(j['dist']['tarball'],timeout=60).read());print(pkg,version,t.stat().st_size,digest(t))
 except Exception as e:save('upstream/'+pkg.replace('/','__').replace('@','')+'.error.json',{'url':u,'error':str(e)});print(pkg,str(e))
