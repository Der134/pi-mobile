from pathlib import Path
import datetime,hashlib,json,subprocess
OUT=Path(__file__).resolve().parent
PROJECT=OUT.parents[4]
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
DS=PROJECT/'docs/pi-1.5-handoff/deepseek-workers/DS1-R2'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
mf=DS/'SHA256.json';data=json.loads(mf.read_text(encoding='utf-8-sig'))
rows=data.get('files',data.get('members',data.get('rows')))
assert len(rows)==82 and sha(mf)=='5897d58ee84762af367fea28bd0e30099d6bc9d7c0c0e19e3db9f41cf9657e95'
for repeat in range(2):
    for row in rows:
        p=DS/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'].lower()
assert {p.relative_to(DS).as_posix() for p in DS.rglob('*') if p.is_file() and p!=mf}=={r['path'] for r in rows}
finalfiles=[]
for name in ['engine_setup.dart','engine_service.dart','engine_runtime_deps.dart','settings_manager.dart','settings_file_lock.dart']:
    rel='app/lib/'+name
    src=WORK/'repo'/rel;target=OUT/'final-app-files'/rel
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(src.read_bytes())
    finalfiles.append({'path':rel,'bytes':src.stat().st_size,'sha256':sha(src)})
enginefiles=[]
for name in ['settings-manager.js','auth-storage.js']:
    p=OUT/'engine-files/pi-apk/dist/core'/name
    enginefiles.append({'path':'pi-apk/dist/core/'+name,'bytes':p.stat().st_size,'sha256':sha(p),'role':'unbundled module only'})
statuses=[]
for label,repo in [('root',PROJECT),('app',PROJECT/'pipocket')]:
    result=subprocess.run(['git','-C',str(repo),'status','--porcelain=v1','-uno'],capture_output=True,check=True)
    (OUT/(label+'-after.txt')).write_bytes(result.stdout)
    statuses.append({'repo':label,'sameTrackedStatusAsStart':result.stdout==(OUT/(label+'-before.txt')).read_bytes(),'note':'Concurrent parent work is not attributed to this child from status alone'})
interface={'classification':'FACT','settingsPatch':'product-settings-closeout-on-ds1-r2.patch','authPatchAfterSettings':'product-auth-common-lock.patch','engineModulePatches':['engine-settings-first-create.patch','engine-auth-first-create.patch'],'testPatches':['tests-settings-closeout.patch','tests-auth-common-lock.patch','tests-existing-contract-adaptation.patch','tests-engine-first-create.patch'],'appFinalFiles':finalfiles,'engineModules':enginefiles,'actualBundlePatchedByThisChild':False,'androidOrDeviceTestedByThisChild':False,'rootIntegrationNotes':['Preserve DS2 lens ensure/reset and stack fix while merging EngineSetup','Preserve DS2 EngineStartupIo.ensureLens alongside prepareSettingsRuntime','Root is adding native libraries and excluding unrelated lens work from settings helper context','Root/bundle_runtime_closeout must patch or correctly rebuild actual CLI chunks and validate actual CLI before new asset acceptance','First save may expand APK runtime assets but never starts a resident engine or uses network','Helper auth stale30s matches actual async auth storage; settings stale10s and wait5s retained']}
(OUT/'INTERFACE-ROOT.json').write_text(json.dumps(interface,ensure_ascii=False,indent=2),encoding='utf8')
operations=[]
for name in ['INPUTS.json','red.json','final-green.json','auth-red.json','auth-green.json','REGRESSIONS.json','engine-create-red.json','engine-create-green.json','auth-init-red-independent.json','auth-init-green-independent.json','FINAL-CHECKS.json','SETTINGS-PATCH-VERIFICATION.json','AUTH-PATCH-VERIFICATION.json','TEST-PATCH-VERIFICATION.json','ENGINE-FIRST-CREATE-PATCH.json','ENGINE-AUTH-FIRST-CREATE-PATCH.json','ENGINE-TEST-PATCH.json']:
    operations.append({'record':name,'sha256':sha(OUT/name)})
(OUT/'OPERATIONS.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in operations),encoding='utf8')
(OUT/'FINAL-DELIVERY-CHECK.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'sealedR2Members':82,'doubleReadAllMatch':True,'sharedAppWrittenByThisChild':False,'repoStatuses':statuses,'appFiles':finalfiles,'engineModules':enginefiles,'nativeAndroidDependenciesProven':False,'actualBundledCliProven':False,'fullLogicSuiteRerun':False,'deviceActions':0},indent=2),encoding='utf8')
(OUT/'CHANGED_FILES.json').write_text(json.dumps({'classification':'FACT','appProductFiles':finalfiles,'engineModuleFiles':enginefiles,'sharedAppChanges':[],'sealedWorkerChanges':[],'permanentRulesChanged':[],'scope':'Own TEMP and this delivery only; no new libraries, devices, paid calls, or commits'},indent=2),encoding='utf8')
(OUT/'OPEN-ITEMS.json').write_text(json.dumps({'owner':'root','items':[{'id':'DS1-DIRECT-1','status':'UNKNOWN','missingEvidence':'Actual CLI bundle alignment and real bundled entry tests for both engine module fixes'},{'id':'DS1-DIRECT-2','status':'UNKNOWN','missingEvidence':'Final combined App analyze/full logic/runtime and asset identity after DS2 and root native/lens integration'},{'id':'DS1-DIRECT-3','status':'UNKNOWN','missingEvidence':'Actual Android libnode/node_libs first-save dependency closure and phone/tablet helper lifetime/budget/error screenshots'},{'id':'DS1-DIRECT-4','status':'UNKNOWN','missingEvidence':'Final packaged MCP App and engine bundle common-lock proof; root handles MCP'},{'id':'DS1-DIRECT-5','status':'UNKNOWN','missingEvidence':'Exact external writers for models.json/engine_args.json beyond the audited App queue and read-only registry/config load; no claim arbitrary external writers are excluded'}]},indent=2),encoding='utf8')
(OUT/'OWNED-TEMP.json').write_text(json.dumps({'root':str(WORK),'ownership':'Created by this child prepare.py; all task-specific fixtures/check copies under this root','oldRetainedRootsIncluded':False},indent=2),encoding='utf8')
print(json.dumps({'sealedR2MembersMatch':82,'appProductFiles':len(finalfiles),'engineModules':len(enginefiles),'repoStatuses':statuses}))
