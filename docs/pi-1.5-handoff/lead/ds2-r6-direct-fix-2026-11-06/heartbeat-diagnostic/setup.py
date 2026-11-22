import hashlib,io,json,os,pathlib,tarfile,uuid,zipfile
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
source=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('heartbeat-'+uuid.uuid4().hex[:16]);root.mkdir()
(out/'WORK-ROOT.json').write_text(json.dumps({'root':str(root)},indent=2),encoding='utf8')
with zipfile.ZipFile(source) as z:
    data=z.read('app/assets/engine/pi.tgz')
assert hashlib.sha256(data).hexdigest()=='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'
with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as tar:
    members=tar.getmembers()
    for m in members:
        p=pathlib.PurePosixPath(m.name)
        if p.is_absolute() or '..' in p.parts or m.issym() or m.islnk() or not (m.isfile() or m.isdir()):raise ValueError('unsafe member '+m.name)
    tar.extractall(root,filter='data')
for name in ['home','agent','work']:(root/name).mkdir()
print(json.dumps({'root':str(root),'piArchiveSha256':hashlib.sha256(data).hexdigest(),'members':len(members)}))
