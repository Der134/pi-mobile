from pathlib import Path
import hashlib,json,shutil,subprocess,zipfile

OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text(encoding='utf8'))
owned=Path(meta['ownedRoot']);app=Path(meta['app']);mirror=owned/'build-mirror/app'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for check in ['after','analyze']:
    row=json.loads((OUT/(check+'-command.json')).read_text(encoding='utf8'))
    assert row['exit']==0 and row['providerSha256']==sha(app/'lib/ui/providers_page.dart')
commands=json.loads((OUT/'build-commands.json').read_text(encoding='utf8'))
assert commands[-1]['name']=='flutter-build' and commands[-1]['exit']==0
assert 'Built build' in (OUT/'flutter-build.stdout').read_text(encoding='utf8',errors='replace')
apk=mirror/'build/app/outputs/flutter-apk/app-debug.apk';expected=sha(apk)
assert expected!='c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6'
assets=[]
with zipfile.ZipFile(apk) as z,zipfile.ZipFile(OUT/'candidate-source.zip') as source:
    assert z.testzip() is None
    for member in source.namelist():
        if member.startswith('app/assets/engine/') and not member.endswith('/'):
            apk_member='assets/flutter_assets/'+member.removeprefix('app/')
            a=source.read(member);b=z.read(apk_member)
            assert a==b
            assets.append({'path':member,'sha256':hashlib.sha256(a).hexdigest(),'apkMember':apk_member,'byteEqual':True})
    manifest=json.loads(z.read('assets/flutter_assets/assets/engine/engine_manifest.json'))
assert manifest=={'assetVersion':13,'piVersion':'1.5.0'}
dst=OUT/'pipocket-C4-R2-provider-debug.apk';assert not dst.exists();shutil.copyfile(apk,dst)
hashes=[sha(apk),sha(dst),sha(apk),sha(dst)];assert all(x==expected for x in hashes)
with zipfile.ZipFile(dst) as z:assert z.testzip() is None
argv=['D:/Android/sdk/build-tools/36.0.0/aapt.exe','dump','badging',str(dst)]
p=subprocess.run(argv,cwd=OUT,capture_output=True)
(OUT/'apk-badging.stdout').write_bytes(p.stdout);(OUT/'apk-badging.stderr').write_bytes(p.stderr)
assert p.returncode==0 and b"package: name='com.pipocket.pipoc.debug'" in p.stdout
logic_path=OUT/'logic-command.json';logic=json.loads(logic_path.read_text(encoding='utf8')) if logic_path.exists() else None
binding={'classification':'FACT','validationOrdering':'Isolated debug device candidate; actual completed logic status is recorded below; no formal release acceptance claimed',
    'sha256':expected,'bytes':dst.stat().st_size,'package':'com.pipocket.pipoc.debug','sourceArchiveSha256':sha(OUT/'candidate-source.zip'),
    'providerSha256':sha(app/'lib/ui/providers_page.dart'),'mirrorApk':str(apk),'fourSourceDeliveryReads':hashes,'zipValid':True,'manifest':manifest,
    'engineAssets':assets,'piTgzSha256':next(row['sha256'] for row in assets if row['path'].endswith('/pi.tgz')),
    'allEngineAssetBytesMatchSource':True,'logicStatus':'pending' if logic is None else ('exit0' if logic['exit']==0 else 'failed'),
    'logicCommand':logic,'deviceInstalledHash':'UNKNOWN pending root actual device replay','originalSourceSha256':meta['sourceArchiveSha256'],
    'productChanges':['app/lib/ui/providers_page.dart'],'newTest':'app/test/runtime/provider_form_lifecycle_test.dart'}
(OUT/'APK-BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf8')
(OUT/'publish-command.json').write_text(json.dumps({'argv':argv,'cwd':str(OUT),'exit':p.returncode},indent=2)+'\n',encoding='utf8')
print(json.dumps({'apk':str(dst),'sha256':expected,'logicStatus':binding['logicStatus'],'assets':len(assets)}))
