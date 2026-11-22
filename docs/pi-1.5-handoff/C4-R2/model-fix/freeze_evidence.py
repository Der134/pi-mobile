from pathlib import Path
import hashlib,json,shutil,zipfile
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text())
owned=Path(meta['ownedRoot']);repo=Path(meta['repo']);app=Path(meta['app'])
assert owned.name=='pipocket-C4-R2-model-fix-c9d8o2y8'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
with zipfile.ZipFile(OUT/'candidate-source.zip') as source:
 for n in source.namelist():
  data=source.read(n)
  assert data==(repo/n).read_bytes()
  rows.append({'path':n,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 assert len(rows)==602
 with zipfile.ZipFile(OUT.parent/'consumer-fix/candidate-source.zip') as before:
  old=set(before.namelist());new=set(source.namelist())
  changed=[n for n in sorted(old&new) if before.read(n)!=source.read(n)]
  assert changed==['app/lib/chat_page.dart']
  assert new-old=={'app/test/runtime/model_picker_lifecycle_test.dart'}
  assert not old-new
 with zipfile.ZipFile(OUT.parent.parent/'C3-R4/final-v2/candidate-source.zip') as original:
  old=set(original.namelist());new=set(source.namelist())
  aggregate=[n for n in sorted(old&new) if original.read(n)!=source.read(n)]
  added=sorted(new-old)
  assert aggregate==['app/lib/chat_page.dart','app/lib/ui/providers_page.dart']
  assert added==['app/test/runtime/model_picker_lifecycle_test.dart','app/test/runtime/provider_form_lifecycle_test.dart']
(OUT/'SOURCE-MANIFEST.json').write_text(json.dumps({'classification':'FACT','sourceArchiveSha256':sha(OUT/'candidate-source.zip'),
 'files':rows,'changedFromProvider':changed,'aggregateChangedFromC3':aggregate,'aggregateAddedTests':added},indent=2)+'\n',encoding='utf8')
out=OUT/'host-evidence';out.mkdir(exist_ok=True)
host=[]
for rel in ['widget-support/commands.jsonl','widget-support/pihome/settings.json']:
 p=owned/rel;dst=out/p.name;shutil.copyfile(p,dst)
 host.append({'source':str(p),'archive':dst.relative_to(OUT).as_posix(),'sha256':sha(dst),'scope':'actual host UI test with fake local RPC transport; not upstream registry/device proof'})
settings=json.loads((out/'settings.json').read_text())
assert settings['defaultProvider']=='openai' and settings['defaultModel']=='probe-c4-r2-model'
for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
 p=owned/'build-mirror/app/android'/rel;dst=OUT/'build-inputs/android'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 host.append({'source':str(p),'archive':dst.relative_to(OUT).as_posix(),'sha256':sha(dst),'scope':'build wrapper copied read-only from shared source'})
(OUT/'HOST-EVIDENCE.json').write_text(json.dumps({'classification':'FACT','rows':host,'settingsDefaultsVerified':True,'deviceActions':0,'deniedTempAccessed':False},indent=2)+'\n',encoding='utf8')
print(json.dumps({'files':len(rows),'aggregateProduct':aggregate,'tests':added,'sourceSha256':sha(OUT/'candidate-source.zip')}))
