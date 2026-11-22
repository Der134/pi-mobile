from pathlib import Path
import tarfile, hashlib, json
out=Path(__file__).parent
archive=out.parents[2]/'C2-R5/lens-assets-candidate.tgz'
assert archive.exists(), archive
with tarfile.open(archive,'r:gz') as t:
    files={m.name.removeprefix('package/'):hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}
manifest=dict(version=1,piLensVersion='4.4.8',archiveSha256=hashlib.sha256(archive.read_bytes()).hexdigest(),nativeSha256='ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def',files=files)
(out/'previous-lens-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print('previous manifest',len(files))
