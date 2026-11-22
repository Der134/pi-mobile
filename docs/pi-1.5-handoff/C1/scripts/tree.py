from run import *
import urllib.request
url='https://api.github.com/repos/earendil-works/pi/git/trees/f9a26365568127461c47a07a37dcb42c140a3ac5?recursive=1'
data=urllib.request.urlopen(url,timeout=40).read();p=OUT/'upstream/tree.json';p.write_bytes(data);j=json.loads(data)
paths=[x['path'] for x in j['tree'] if x['path'].startswith('packages/ai/test/') and any(k in x['path'] for k in ['blank','empty','const','cache','tool','error','classif','vertex'])]
save('upstream/tree-source.json',{'url':url,'sha256':digest(p),'truncated':j.get('truncated')});print('\n'.join(paths))
