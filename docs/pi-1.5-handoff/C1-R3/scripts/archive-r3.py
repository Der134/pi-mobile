from run import *
import gzip,datetime
packet=ROOT/'packet';assert not packet.exists();packet.mkdir()
def shaStream(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
compressed=[];copies=[]
for p in sorted(OUT.rglob('*')):
 if not p.is_file() or p.name=='SHA256.json':continue
 rel=p.relative_to(OUT);q=packet/rel;q.parent.mkdir(parents=True,exist_ok=True)
 if rel.parts[0]=='recovery-r3' and p.stat().st_size>10_000_000:
  q=Path(str(q)+'.gz');before=shaStream(p)
  with p.open('rb') as f,q.open('wb') as raw,gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as dest:shutil.copyfileobj(f,dest,4*1024*1024)
  h=hashlib.sha256();length=0;lines=0
  with gzip.open(q,'rb') as f:
   for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b);length+=len(b);lines+=b.count(b'\n')
  assert length==p.stat().st_size and h.hexdigest()==before
  compressed.append({'originalPath':rel.as_posix(),'originalBytes':length,'originalSha256':before,'jsonlLines':lines,'archivePath':q.relative_to(packet).as_posix(),'archiveBytes':q.stat().st_size,'archiveSha256':shaStream(q),'decompressionVerified':True})
 else:
  shutil.copyfile(p,q);a=shaStream(p);b=shaStream(q);assert a==b;copies.append({'path':rel.as_posix(),'bytes':q.stat().st_size,'sha256':b})
(packet/'COMPRESSED-RAW.json').write_text(json.dumps(compressed,indent=2),encoding='utf8')
(packet/'ARCHIVE-COPY-VERIFIED.json').write_text(json.dumps({'timeUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'copied':copies,'compressed':compressed,'rawSourceRetainedUntilCleanup':True},indent=2),encoding='utf8')
print('copied',len(copies),'compressed',len(compressed))
