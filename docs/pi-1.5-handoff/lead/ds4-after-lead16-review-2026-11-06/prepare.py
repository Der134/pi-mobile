from pathlib import Path
import hashlib
import io
import json
import stat
import subprocess
import tarfile
import tempfile
import zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
delivery=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert not (out/'TEMP.json').exists()
manifest=json.loads((delivery/'SHA256.json').read_text(encoding='utf-8-sig'))
rows=manifest['files']
for repeat in range(2):
    for row in rows:
        p=delivery/row['path']
        assert p.resolve().is_relative_to(delivery.resolve()) and not p.is_symlink()
        data=p.read_bytes()
        assert len(data)==row['bytes'] and sha(data)==row['sha256']
assert {r['path'] for r in rows}=={p.relative_to(delivery).as_posix() for p in delivery.rglob('*') if p.is_file() and p.name!='SHA256.json'}
work=Path(tempfile.mkdtemp(prefix='pipocket-ds4-lead-review-20261106-'))
(out/'TEMP.json').write_text(json.dumps({'root':str(work),'owner':'root DS4 independent review 2026-11-06','oldDeniedRootsTouched':False},indent=2),encoding='utf-8')
for label,path in [('root',project),('app',project/'pipocket')]:
    p=subprocess.run(['git','-C',str(path),'status','--porcelain=v1','-uno'],capture_output=True)
    assert p.returncode==0
    (out/(label+'-status-before.txt')).write_bytes(p.stdout)
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
assert sha(source.read_bytes())=='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None and len(z.infolist())==622
    for m in z.infolist():
        path=Path(m.filename)
        assert not path.is_absolute() and '..' not in path.parts and not stat.S_ISLNK(m.external_attr>>16)
        assert (work/'src'/path).resolve().is_relative_to((work/'src').resolve())
    z.extractall(work/'src')
assets={}
for name,expected in [('pi.tgz','0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'),('npm.tgz','cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866')]:
    raw=(work/'src/app/assets/engine'/name).read_bytes()
    assert sha(raw)==expected
    target=work/'root/runtime'
    target.mkdir(parents=True,exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            assert (target/m.name).resolve().is_relative_to(target.resolve()),m.name
            assert m.isfile() or m.isdir() or m.issym() or m.islnk(),m.name
        tar.extractall(target,filter='data')
    assets[name]={'sha256':expected,'bytes':len(raw)}
for name in ['agent','home','cwd','logs','tmp']:(work/'root'/name).mkdir(exist_ok=True)
(work/'tools/scenarios').mkdir(parents=True)
result={'originalManifestSha256':sha((delivery/'SHA256.json').read_bytes()),'members':len(rows),'bytes':sum(r['bytes'] for r in rows),'doubleReadMatch':True,'sourceSha256':sha(source.read_bytes()),'sourceMembers':622,'assets':assets,'work':str(work)}
(out/'INPUT-VERIFICATION.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result),flush=True)
