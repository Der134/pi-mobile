from pathlib import Path
import datetime
import hashlib
import json
import subprocess
import zipfile

out=Path(__file__).resolve().parent
project=out.parents[3]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
workers=[]
for name in ['DS1-R2','DS2-R2','DS3-R2']:
    root=project/'docs/pi-1.5-handoff/deepseek-workers'/name
    data=json.loads((root/'SHA256.json').read_text(encoding='utf-8-sig'))
    rows=data.get('files',data.get('rows',data.get('members')))
    names=set()
    for _ in range(2):
        for row in rows:
            p=root/row['path']
            assert p.resolve().is_relative_to(root.resolve())
            assert p.is_file() and sha(p)==row['sha256'].lower() and p.stat().st_size==row['bytes']
            names.add(p.relative_to(root).as_posix())
    assert names=={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='SHA256.json'}
    workers.append({'worker':name,'members':len(rows),'manifestSha256':sha(root/'SHA256.json'),'doubleReadMatch':True})
final=out/'FINAL16'
source=final/'candidate-source.zip'
assert sha(source)=='7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659'
meta=json.loads((out/'TEMP.json').read_text())
rows=json.loads((final/'SOURCE-BEFORE-BUILD.json').read_text())
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    for row in rows:
        assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
        assert sha(Path(meta['repo'])/row['path'])==row['sha256']
apk=final/'pipocket-engine16-lead-debug.apk'
expected='59617510bb8e5b742cbfb54b30e80d1c126766c304e96c7aa1df3f6d0c34555a'
mirror=Path(meta['root'])/'build-debug-v2/app/build/app/outputs/flutter-apk/app-debug.apk'
installed=final/'tablet/installed-base.apk'
assert sha(apk)==sha(mirror)==sha(installed)==expected
with zipfile.ZipFile(apk) as z: assert z.testzip() is None
with zipfile.ZipFile(installed) as z: assert z.testzip() is None
statuses={}
for label,root in [('app',project/'pipocket'),('root',project)]:
    p=subprocess.run(['git','-C',str(root),'status','--porcelain=v1','-uno'],capture_output=True)
    assert p.returncode==0
    (out/(label+'-status-final.txt')).write_bytes(p.stdout)
    before=(out/(label+'-status-before.txt')).read_bytes()
    if label=='app':assert p.stdout==before
    else:
        filtered=lambda b:[line for line in b.splitlines() if not line.endswith((b' CHANGELOG.md',b' TODO.md'))]
        assert filtered(p.stdout)==filtered(before),(before,p.stdout)
    statuses[label]={'sameTrackedStatusExcludingIntendedRootDocs':True,'finalStatusSha256':hashlib.sha256(p.stdout).hexdigest()}
for worker in range(1,7):
    p=out/f'DS-RETURN/DS{worker}.md'
    text=p.read_text(encoding='utf-8')
    assert text.endswith((out/'DS-RETURN/COMMON.md').read_text(encoding='utf-8')+'\n')
    assert expected in text or worker!=6
    assert '7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659' in text
record={'at':datetime.datetime.now().astimezone().isoformat(),'originalWorkerInputs':workers,'sourceArchiveMembers':len(rows),'sourceEveryByteStillMatches':True,'apkMirrorDeliveryInstalledSha256':expected,'zipTests':True,'repositoryStatuses':statuses,'workerPromptsFullCommonEmbedded':6,'gate':json.loads((final/'GATE.json').read_text()),'deviceCleanup':json.loads((final/'tablet/CLEANUP.json').read_text())}
(out/'FINAL-CHECKS.json').write_text(json.dumps(record,indent=2),encoding='utf8')
operations=[]
for p in [*out.glob('*.json'),*final.glob('*.json'),* (final/'tablet').glob('*COMMANDS.json'),out/'BUNDLE-V2/CLI-green.json',out/'BUNDLE-V2/SCHEMA-MAIN-CLI.json']:
    data=json.loads(p.read_text(encoding='utf-8-sig'))
    values=data if isinstance(data,list) else [data]
    for value in values:
        if isinstance(value,dict) and 'argv' in value:
            operations.append({'source':p.relative_to(out).as_posix(),'sourceSha256':sha(p),'command':{k:value[k] for k in ['argv','cwd','exit','startedAt','finishedAt','seconds','durationSeconds'] if k in value}})
with (out/'OPERATIONS.jsonl').open('w',encoding='utf8',newline='\n') as f:
    f.write(json.dumps({'kind':'scope','note':'Index of durable recorded command metadata; original stdout/stderr and nested records remain in named evidence files. Exploratory tool-only reads are not presented as complete raw process logs.'})+'\n')
    for row in operations:f.write(json.dumps(row,ensure_ascii=False)+'\n')
print(json.dumps({'inputMembers':sum(w['members'] for w in workers),'sourceFiles':len(rows),'prompts':6,'sharedAppTrackedStatusUnchanged':True,'apkThreeHashesMatch':True,'operationsIndexed':len(operations)}))
