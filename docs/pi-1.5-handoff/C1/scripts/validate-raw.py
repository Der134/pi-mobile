from run import *
# Verify all retained raw gzip streams and output JSON are readable; this does not reclassify test results.
import gzip
count=0
for p in OUT.rglob('*.gz'):
 if p.name.endswith('.tar.gz'):continue
 with gzip.open(p,'rb') as f:
  while f.read(1024*1024):pass
 count+=1
save('RAW-INTEGRITY.json',{'gzipStreams':count,'allGzipStreamsDecoded':True,'authJsonFiles':[p.relative_to(OUT).as_posix() for p in OUT.rglob('*') if p.is_file() and p.name.lower()=='auth.json']})
assert not json.loads((OUT/'RAW-INTEGRITY.json').read_text())['authJsonFiles']
print(count,'gz streams decoded')
