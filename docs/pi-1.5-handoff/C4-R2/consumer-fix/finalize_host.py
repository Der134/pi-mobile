"""Freeze read-only host/device references; no device calls or product writes."""
from pathlib import Path
import hashlib
import json
import struct
import zipfile

OUT=Path(__file__).resolve().parent
R2=OUT.parent
REVIEW=R2/'review'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
meta=load(OUT/'OWNERSHIP.json')
owned=Path(meta['ownedRoot'])
assert owned.name=='pipocket-C4-R2-provider-fix-mln4dstn'
assert owned.parent==Path('C:/Users/12648/AppData/Local/Temp')

# Only known synthetic fixtures made by this task are archived. No user paths.
archive=OUT/'host-fixtures.zip'
inventory=[]
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
    for fixture in sorted(owned.glob('fixture-*')):
        for filename in ['models.json','auth.json']:
            p=fixture/'pihome'/filename
            value=load(p)
            if filename=='auth.json':
                assert value['openai']['key'].startswith('synthetic-c4-')
            else:
                assert 'C4-R2-BASEURL-731' in p.read_text(encoding='utf-8')
            member=p.relative_to(owned).as_posix()
            z.write(p,member)
            inventory.append({'path':member,'bytes':p.stat().st_size,'sha256':sha(p),'synthetic':True})
    for name in ['checks-evidence','checks-support','checks-tmp','build-tmp']:
        files=[p for p in (owned/name).rglob('*') if p.is_file()]
        assert not files, (name,'unexpected retained check data')
write(OUT/'HOST-ARCHIVE.json',{'classification':'FACT','archive':archive.name,'sha256':sha(archive),
    'fixtureFiles':inventory,'checkDirectoriesEmpty':['checks-evidence','checks-support','checks-tmp','build-tmp'],
    'stdoutStderrAlreadyPersisted':True,'realUserFilesRead':0})

baseline=OUT.parent.parent/'C3-R4/final-v2/candidate-source.zip'
with zipfile.ZipFile(baseline) as before,zipfile.ZipFile(OUT/'candidate-source.zip') as after:
    old={n for n in before.namelist() if not n.endswith('/')}
    new={n for n in after.namelist() if not n.endswith('/')}
    changed=[n for n in sorted(old&new) if before.read(n)!=after.read(n)]
    assert changed==['app/lib/ui/providers_page.dart'],changed
    assert new-old=={'app/test/runtime/provider_form_lifecycle_test.dart'}
    assert not old-new
    assert after.read('app/lib/ui/providers_page.dart')==(OUT/'providers_page.dart').read_bytes()
    assert after.read('app/test/runtime/provider_form_lifecycle_test.dart')==(OUT/'provider_form_lifecycle_test.dart').read_bytes()
    assert before.read('app/lib/ui/providers_page.dart')==(OUT/'providers_page.before.dart').read_bytes()
    write(OUT/'FINAL-SOURCE-DIFF.json',{'classification':'FACT','baselineSha256':sha(baseline),
        'finalSha256':sha(OUT/'candidate-source.zip'),'baselineFiles':len(old),'finalFiles':len(new),
        'changed':changed,'added':sorted(new-old),'removed':sorted(old-new),
        'settingsManagerByteEqual':before.read('app/lib/settings_manager.dart')==after.read('app/lib/settings_manager.dart')})

records=[json.loads(line) for line in (R2/'tablet/commands.jsonl').read_text(encoding='utf-8').splitlines()]
device=[]
for stage,actual_name,raw_name,label in [
    ('saved','models-final-saved-exact.actual.json','models-final-saved-exact','145-saved-final-green'),
    ('cleared','models-final-cleared.actual.json','models-final-cleared','151-cleared-final-green')]:
    actual=R2/'tablet'/actual_name
    raw=R2/'tablet'/(raw_name+'.stdout')
    assert actual.read_bytes()==raw.read_bytes()
    expected=R2/'consumer-prep'/('models.expected-'+stage+'.json')
    assert load(actual)==load(expected)
    command=next(row for row in reversed(records) if row['name']==raw_name)
    assert command['exit']==0
    assert command['argv'][-4:]==['run-as','com.pipocket.pipoc.debug','cat','files/pihome/models.json']
    shot=R2/'tablet'/(label+'.png')
    screen=load(R2/'tablet'/(label+'-screen.json'))
    assert sha(shot)==screen['sha256']
    dimensions=struct.unpack('>II',shot.read_bytes()[16:24])
    assert dimensions in [(2136,3200),(3200,2136)]
    focus=(R2/'tablet'/(label+'-focus.stdout')).read_text(encoding='utf-8')
    focus_line=next(line.strip() for line in focus.splitlines() if 'mCurrentFocus=' in line)
    assert 'com.pipocket.pipoc.debug/' in focus_line
    verify=load(R2/'tablet'/('models-final-'+stage+'.verify.json'))
    assert verify['semanticEquality'] and verify['actualSha256']==sha(actual)
    device.append({'stage':stage,'actual':str(actual.relative_to(R2)),'actualSha256':sha(actual),
        'raw':str(raw.relative_to(R2)),'rawByteEqual':True,'command':command,'semanticEquality':True,
        'expectedSha256':sha(expected),'screenshot':str(shot.relative_to(R2)),
        'screenshotSha256':sha(shot),'dimensions':dimensions,'focus':focus_line,
        'visualReview':'Complete provider list, no red error page; saved shows Base URL override, cleared omits it'})
binding=load(OUT/'APK-BINDING.json')
installed_path=R2/'tablet/INSTALLED-FINAL-APK.json'
installed=load(installed_path)
assert installed['sha256']==binding['sha256']==sha(OUT/'pipocket-C4-R2-provider-debug.apk')
assert installed['sourceArchiveSha256']==binding['sourceArchiveSha256']
assert all(x==binding['sha256'] for x in installed['fourDeliveryDeviceReads'])
pi=next(row['sha256'] for row in binding['engineAssets'] if row['path'].endswith('/pi.tgz'))
assert pi==installed['piTgzSha256']
binding['piTgzSha256']=pi
binding['deviceInstalledHash']=installed['sha256']
binding['deviceEvidence']={'path':'../tablet/INSTALLED-FINAL-APK.json','sha256':sha(installed_path),
    'fourDeliveryDeviceReadsEqual':True,'zipValid':installed['zipValid']}
binding['metadataCorrection']='piTgzSha256 alias added from existing verified engineAssets row; no product/APK bytes changed or reinstall requested'
write(OUT/'APK-BINDING.json',binding)
write(REVIEW/'FINAL-PROVIDER-VERIFY.json',{'classification':'FACT','reviewerDeviceActions':0,
    'preparedExpectedUsedAsDeviceProof':False,'deviceRows':device,'installedBindingSha256':sha(installed_path),
    'sourceDiffSha256':sha(OUT/'FINAL-SOURCE-DIFF.json'),'knownHistoricalProbeConditions':[
        'verify_models utf8-sig codec typo corrected to utf-8-sig before real pull verification',
        'IME mangled input rejected by exact-field gate before final product save',
        'first upgrade helper metadata KeyError followed successful install/pull; read-only binding completion only'],
    'cleanupScope':'Provider-fix host TEMP is owned here; root device TEMP and device/IME restoration belong to root'})
print(json.dumps({'archivedFiles':len(inventory),'deviceRows':len(device),'productChanged':changed,'sourceFiles':len(new)}))
