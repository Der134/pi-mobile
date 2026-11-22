from pathlib import Path
import hashlib,json,shutil,zipfile

OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);repo=Path(meta['repo']);app=Path(meta['app'])
sha=lambda raw:hashlib.sha256(raw).hexdigest()
rows=[]
with zipfile.ZipFile(OUT/'candidate-source.zip') as archive:
    assert archive.testzip() is None
    for member in archive.infolist():
        if member.is_dir():continue
        raw=archive.read(member);actual=(repo/Path(member.filename)).read_bytes();assert raw==actual
        rows.append({'path':member.filename,'bytes':len(raw),'sha256':sha(raw)})
(OUT/'SOURCE-MANIFEST.json').write_text(json.dumps({'classification':'FACT','sourceArchiveSha256':sha((OUT/'candidate-source.zip').read_bytes()),'files':rows,'filesMatchActuallyCheckedSource':True},indent=2)+'\n',encoding='utf8')
sdk=Path('F:/flutter-sdk/packages/flutter/lib/src')
excerpts=[]
for member,start,end in [('widgets/routes.dart',110,124),('widgets/navigator.dart',428,481),('widgets/framework.dart',6277,6284)]:
    raw=(sdk/member).read_bytes();lines=raw.decode('utf8').splitlines()
    excerpts.append({'path':str(sdk/member),'sha256':sha(raw),'start':start,'end':end,'lines':[{'line':n,'text':lines[n-1]} for n in range(start,end+1)]})
(OUT/'SDK-LIFECYCLE-EVIDENCE.json').write_text(json.dumps(excerpts,indent=2)+'\n',encoding='utf8')
fixtures=sorted(owned.glob('fixture-*'),key=lambda p:p.name)
host=[]
for stage,folder in zip(['saved','cleared'],fixtures[-2:]):
    source=folder/'pihome/models.json';raw=source.read_bytes();value=json.loads(raw)
    expected=json.loads((OUT.parent/'consumer-prep'/('models.expected-'+stage+'.json')).read_text(encoding='utf8'))
    assert value==expected
    dest=OUT/'host-models-evidence'/('models-'+stage+'.actual.json');dest.parent.mkdir(exist_ok=True);dest.write_bytes(raw)
    host.append({'stage':stage,'source':str(source),'archive':str(dest.relative_to(OUT)),'sha256':sha(raw),'semanticEquality':True,'selection':'two most recent fixture directories created by the frozen two-case widget suite'})
(OUT/'HOST-MODELS-EVIDENCE.json').write_text(json.dumps({'classification':'FACT','scope':'Actual files written by host widget SettingsManager path; not device files','rows':host},indent=2)+'\n',encoding='utf8')
wrappers=[]
for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
    source=owned/'build-mirror/app/android'/rel;dest=OUT/'build-inputs/android'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
    wrappers.append({'path':str(dest.relative_to(OUT)),'sha256':sha(dest.read_bytes())})
(OUT/'WRAPPER-INPUTS.json').write_text(json.dumps(wrappers,indent=2)+'\n',encoding='utf8')
binding=json.loads((OUT/'APK-BINDING.json').read_text(encoding='utf8'))
binding['validationOrdering']='Isolated debug candidate; targeted widget, analyze, full original logic and build all completed before this final binding; device replay recorded separately'
binding['logicStatus']='exit0';binding['logicCommand']=json.loads((OUT/'logic-command.json').read_text(encoding='utf8'))
(OUT/'APK-BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8')
print(json.dumps({'sourceFiles':len(rows),'hostActualFiles':len(host),'logicStatus':binding['logicStatus']}))
