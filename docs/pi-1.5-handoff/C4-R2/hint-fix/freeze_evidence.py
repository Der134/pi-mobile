from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,tempfile,zipfile
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text());owned=Path(meta['ownedRoot']);repo=Path(meta['repo'])
assert owned.name=='pipocket-C4-R2-hint-fix-ep9glkoh'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
base=OUT.parent.parent/'C3-R4/final-v2/candidate-source.zip'
rows=[]
with zipfile.ZipFile(OUT/'candidate-source.zip') as final,zipfile.ZipFile(base) as original,zipfile.ZipFile(OUT.parent/'model-fix/candidate-source.zip') as model:
 names=set(final.namelist());old=set(original.namelist());mid=set(model.namelist())
 assert len(names)==602 and names==mid
 changedFromModel=[n for n in sorted(mid) if model.read(n)!=final.read(n)]
 assert changedFromModel==['app/lib/local_commands.dart','app/test/logic/local_commands_test.dart']
 changed=[n for n in sorted(old&names) if original.read(n)!=final.read(n)]
 assert changed==['app/lib/chat_page.dart','app/lib/local_commands.dart','app/lib/ui/providers_page.dart','app/test/logic/local_commands_test.dart']
 added=sorted(names-old)
 assert added==['app/test/runtime/model_picker_lifecycle_test.dart','app/test/runtime/provider_form_lifecycle_test.dart']
 for n in sorted(names):
  data=final.read(n);assert data==(repo/n).read_bytes()
  rows.append({'path':n,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
 productPatch=(OUT.parent/'consumer-fix/provider-form-lifecycle.patch').read_bytes()+(OUT.parent/'model-fix/model-picker-lifecycle.patch').read_bytes()+(OUT/'local-command-product.patch').read_bytes()
 (OUT/'aggregate-product.patch').write_bytes(productPatch)
 testPatch=(OUT/'local-command-tests.patch').read_bytes()
 for n in added:
  testPatch+=''.join(difflib.unified_diff([],final.read(n).decode('utf8').splitlines(keepends=True),fromfile='/dev/null',tofile='b/'+n)).encode('utf8')
 (OUT/'aggregate-tests.patch').write_bytes(testPatch)
 check=Path(tempfile.mkdtemp(dir=owned,prefix='aggregate-patch-check-'))
 for n in changed:
  p=check/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(original.read(n))
 commands=[]
 for patch in ['aggregate-product.patch','aggregate-tests.patch']:
  for options in [['--check'],[]]:
   argv=['git','-c','core.autocrlf=false','apply',*options,str((OUT/patch).resolve())]
   p=subprocess.run(argv,cwd=check,capture_output=True,text=True,encoding='utf8')
   commands.append({'argv':argv,'cwd':str(check),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr});assert p.returncode==0
 for n in changed+added:assert (check/n).read_bytes()==final.read(n)
 write(OUT/'AGGREGATE-PATCH-VERIFY.json',{'classification':'FACT','commands':commands,
  'allSixChangedOrAddedFilesByteEqual':True,'files':[{'path':n,'sha256':sha(check/n)} for n in changed+added]})
write(OUT/'SOURCE-MANIFEST.json',{'classification':'FACT','sourceArchiveSha256':sha(OUT/'candidate-source.zip'),
 'files':rows,'filesCount':len(rows),'changedFromModel':changedFromModel,'changedFromC3':changed,'addedFromC3':added,
 'productFilesChanged':3,'existingTestChanged':1,'newRuntimeTestFiles':2,'settingsManagerByteEqual':True,
 'allAssetsByteEqual':True,'dependenciesByteEqual':True,'versionByteEqual':True})
host=OUT/'host-evidence';host.mkdir(exist_ok=True);hostRows=[]
for rel in ['widget-support/commands.jsonl','widget-support/pihome/settings.json']:
 p=owned/rel;dst=host/p.name;shutil.copyfile(p,dst)
 hostRows.append({'source':str(p),'archive':dst.relative_to(OUT).as_posix(),'sha256':sha(dst),'scope':'actual host widget output with controlled fake RPC transport; not device/upstream registry proof'})
settings=json.loads((host/'settings.json').read_text());assert settings['defaultProvider']=='openai' and settings['defaultModel']=='probe-c4-r2-model'
shutil.copyfile(OUT.parent/'model-fix/fixture-engine.js',OUT/'fixture-engine.js')
for rel in ['gradlew','gradlew.bat','gradle/wrapper/gradle-wrapper.jar']:
 p=owned/'build-mirror/app/android'/rel;dst=OUT/'build-inputs/android'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
 hostRows.append({'source':str(p),'archive':dst.relative_to(OUT).as_posix(),'sha256':sha(dst),'scope':'wrapper copied read-only from shared source'})
write(OUT/'HOST-EVIDENCE.json',{'classification':'FACT','rows':hostRows,'settingsDefaultsVerified':True,'deviceActions':0,'deniedTempAccessed':False})
refs=[]
for rel,ranges in [('web-prep/closure/fixed-index.js',[(27276,27288),(28750,28764),(28784,28802)]),
                   ('tablet/engine-web-provider-build.log',[(136,138)])]:
 p=OUT.parent/rel;data=p.read_bytes();lines=data.decode('utf8').splitlines()
 refs.append({'path':'../'+rel,'sha256':hashlib.sha256(data).hexdigest(),
  'excerpts':[{'start':a,'end':b,'lines':[{'line':i,'text':lines[i-1]} for i in range(a,b+1)]} for a,b in ranges]})
write(OUT/'HINT-SOURCE-EVIDENCE.json',{'classification':'FACT','refs':refs,'claim':'fixed websearch starts local browser curator; xdg-open failed on actual Android; triggerTurn may request model response','noNewBrowserEntry':True})
binding=json.loads((OUT/'APK-BINDING.json').read_text())
for filename,expected in [('candidate-source.zip',binding['sourceArchiveSha256']),('pipocket-C4-R2-final-debug.apk',binding['sha256'])]:
 assert [sha(OUT/filename),sha(OUT/filename)]==[expected,expected]
 with zipfile.ZipFile(OUT/filename) as z:assert z.testzip() is None
print(json.dumps({'sourceSha256':binding['sourceArchiveSha256'],'apkSha256':binding['sha256'],'files':len(rows),'products':3,'patchProof':'six files exact'}))
