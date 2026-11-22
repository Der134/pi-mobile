from run import *
import urllib.request,tarfile,base64
pkg='@typescript/typescript-win32-x64';u='https://registry.npmjs.org/'+pkg.replace('/','%2f')+'/7.0.2';data=urllib.request.urlopen(u,timeout=30).read();meta=json.loads(data);(OUT/'upstream/typescript-win32-x64.metadata.json').write_bytes(data);archive=OUT/'upstream/typescript-win32-x64.tgz';archive.write_bytes(urllib.request.urlopen(meta['dist']['tarball'],timeout=90).read())
types=ROOT/'types';types.mkdir(exist_ok=True);modules=types/'node_modules';modules.mkdir(exist_ok=True)
for name,pkg in [('typescript','typescript'),('typescript-win32-x64','@typescript/typescript-win32-x64'),('earendil-works__pi-coding-agent','@earendil-works/pi-coding-agent'),('earendil-works__pi-ai','@earendil-works/pi-ai'),('earendil-works__pi-agent-core','@earendil-works/pi-agent-core'),('earendil-works__pi-schema','@earendil-works/pi-schema')]:
 archive=OUT/'upstream'/(name+'.tgz');metadata=json.loads((OUT/'upstream'/(name+'.metadata.json')).read_text());expected=metadata['dist']['integrity'];actual='sha512-'+base64.b64encode(hashlib.sha512(archive.read_bytes()).digest()).decode();assert actual==expected
 dest=modules/pkg;dest.mkdir(parents=True,exist_ok=True)
 with tarfile.open(archive) as t:
  for member in t.getmembers():
   if member.name=='package':continue
   member.name=member.name.removeprefix('package/');t.extract(member,dest,filter='data')
# Existing complete 1.5 dependency graph, declarations from exact published packages remain separate.
engine=ROOT/'engine150/pi-apk/node_modules'
for p in engine.iterdir():
 if p.is_dir():
  if p.name.startswith('@'):
   for q in p.iterdir():
    dest=modules/p.name/q.name
    if not dest.exists():dest.parent.mkdir(exist_ok=True);shutil.copytree(q,dest)
  elif not (modules/p.name).exists():shutil.copytree(p,modules/p.name)
save('types/lock.json',{'compiler':'typescript@7.0.2','compilerNative':'@typescript/typescript-win32-x64@7.0.2','upstreamRootPackageSha256':digest(OUT/'upstream/package.json'),'nativeTarSha256':digest(OUT/'upstream/typescript-win32-x64.tgz'),'sourceCommit':'f9a26365568127461c47a07a37dcb42c140a3ac5'})
print(run('tsc-version',['D:/Programs/nodejs/node.exe',str(modules/'typescript/bin/tsc'),'--version'],types,timeout=60))
