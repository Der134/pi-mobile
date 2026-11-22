from run import *
import urllib.request,base64
for pkg,version in [('typebox','1.3.27'),('@types/node','22.19.19')]:
 name=pkg.replace('@','').replace('/','__');u='https://registry.npmjs.org/'+pkg.replace('/','%2f')+'/'+version;meta=json.loads(urllib.request.urlopen(u,timeout=30).read());p=OUT/'upstream'/(name+'.metadata.json');p.write_text(json.dumps(meta),encoding='utf-8');t=OUT/'upstream'/(name+'.tgz');t.write_bytes(urllib.request.urlopen(meta['dist']['tarball'],timeout=60).read());assert 'sha512-'+base64.b64encode(hashlib.sha512(t.read_bytes()).digest()).decode()==meta['dist']['integrity']
 dest=ROOT/'types/node_modules'/pkg;dest.mkdir(parents=True,exist_ok=True)
 with tarfile.open(t) as arc:
  for m in arc.getmembers():
   first=m.name.split('/')[0];m.name=m.name[len(first):].lstrip('/')
   if m.name:arc.extract(m,dest,filter='data')
 print(pkg,version,digest(t))
