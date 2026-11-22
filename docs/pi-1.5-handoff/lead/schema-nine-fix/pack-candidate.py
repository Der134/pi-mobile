from pathlib import Path
import gzip,hashlib,io,json,tarfile

out=Path(__file__).resolve().parent
project=out.parents[3]
work=Path(json.loads((out/'work-root.json').read_text(encoding='utf8'))['root'])
runtime=work/'engine-final/pi-apk'
sha=lambda b:hashlib.sha256(b).hexdigest()
original={}
metadata={}
with tarfile.open(project/'docs/pi-1.5-handoff/W3/candidate/app/assets/engine/pi.tgz') as archive:
    for member in archive:
        if member.isfile():
            original[member.name]=sha(archive.extractfile(member).read())
            metadata[member.name]=member
current={('pi-apk/'+p.relative_to(runtime).as_posix()):sha(p.read_bytes()) for p in sorted(runtime.rglob('*')) if p.is_file()}
removed=set(original)-set(current)
changes=[n for n in current if original.get(n)!=current[n]]
assert not removed
assert changes and all(n.startswith('pi-apk/node_modules/@earendil-works/pi-schema/') for n in changes)
destination=out/'candidate/app/assets/engine/pi.tgz'
with destination.open('wb') as raw,gzip.GzipFile(filename='',mode='wb',fileobj=raw,mtime=0,compresslevel=9) as compressed,tarfile.open(fileobj=compressed,mode='w|') as archive:
    for name in current:
        path=runtime/Path(name).relative_to('pi-apk')
        data=path.read_bytes()
        info=tarfile.TarInfo(name)
        info.size=len(data);info.mode=metadata[name].mode if name in metadata else 0o644
        info.mtime=0;info.uid=0;info.gid=0;info.uname='';info.gname=''
        archive.addfile(info,io.BytesIO(data))
roundtrip={}
with tarfile.open(destination) as archive:
    for member in archive:
        assert member.isfile() and not Path(member.name).is_absolute() and '..' not in Path(member.name).parts
        roundtrip[member.name]=sha(archive.extractfile(member).read())
assert roundtrip==current
hash1=sha(destination.read_bytes());hash2=sha(destination.read_bytes());assert hash1==hash2
result={'assetVersion':14,'piVersion':'1.5.0','bytes':destination.stat().st_size,'sha256':hash1,'secondReadSha256':hash2,'members':len(current),'roundtripMatch':True,'changed':changes,'removed':sorted(removed),'unchangedFiles':len([n for n in current if n not in changes]),'unchangedOutsideSchema':len([n for n in current if not n.startswith('pi-apk/node_modules/@earendil-works/pi-schema/')]),'files':current}
(out/'asset-verification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in result.items() if k not in ('files','changed')}))
