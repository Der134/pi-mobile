import hashlib, json, os, pathlib, shutil, stat, subprocess, tarfile, tempfile, uuid, zipfile

ROOT = pathlib.Path('F:/workspace/pi-mobile')
OUT = ROOT / 'docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/integration'
R6 = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R6'
ZIP = ROOT / 'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
DS5 = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS5-after-lead16/after-images'
DS4 = ROOT / 'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16-R1/run2-20261106-0525/bundles/schema-documents-bundle-runtime.zip'
EXPECTED = {'source':'7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659', 'apk':'d3c4d21261da2870f78b12f9002def792408c420973c7abcce9190afb4322d81','ds4':'ddbd6a225e4132d478063864795819375137982d55d8a7449a7a23d453aacf87','asset17':'74b423ee11749049bf69b7cfd92d21929557286077f16f4ac5010b2b1b48b749','asset17manifest':'9e9e4916673cf995227eb972a7b3e86bfd51819b1b586f59a07dc0b638d20e65'}
def sha(data): return hashlib.sha256(data).hexdigest()
def filehash(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        while b:=f.read(1024*1024): h.update(b)
    return h.hexdigest()
def check(value, expected, name):
    if value != expected: raise ValueError(f'{name}: expected {expected}, got {value}')
def portable(path): return pathlib.Path(path.replace('\\','/'))
def good_name(name):
    p=pathlib.PurePosixPath(name.replace('\\','/'))
    return not p.is_absolute() and '..' not in p.parts and ':' not in name
def run(args, cwd=None):
    p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,encoding='utf-8',errors='replace')
    return {'args':list(map(str,args)),'cwd':str(cwd) if cwd else None,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
def main():
    check(os.environ['TEMP'].lower(),r'd:\piandroidtemp\temp','TEMP')
    check(os.environ['TMP'].lower(),r'd:\piandroidtemp\temp','TMP')
    check(os.environ['TMPDIR'].lower(),r'd:\piandroidtemp\temp','TMPDIR')
    base=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])
    work=base / ('codex-integration-'+uuid.uuid4().hex[:16]); work.mkdir()
    data={'workRoot':str(work),'temp':tempfile.gettempdir(),'inputs':{},'patches':[], 'assetChecks':{}, 'apk':{},'ds4':{}}
    (OUT/'WORK-ROOT.json').write_text(json.dumps({'root':str(work)},indent=2),encoding='utf-8')
    for name,path in [('source',ZIP),('apk',R6/'artifacts/pipocket-ds2r4-debug.apk'),('ds4',DS4),('asset17',DS5/'pi-asset17-provisional.tgz'),('asset17manifest',DS5/'engine_manifest-asset17.json')]:
        data['inputs'][name]={'path':str(path),'sha256':filehash(path),'bytes':path.stat().st_size}
        check(data['inputs'][name]['sha256'],EXPECTED[name],name)
    source=work/'source'; source.mkdir()
    with zipfile.ZipFile(ZIP) as z:
        check(z.testzip(),None,'source testzip')
        names=z.namelist(); check(len(names),622,'source member count')
        check(len(set(names)),len(names),'source duplicates')
        for i in z.infolist():
            if not good_name(i.filename) or stat.S_ISLNK(i.external_attr >> 16): raise ValueError('unsafe source member '+i.filename)
        z.extractall(source)
    changes=json.loads((R6/'CHANGED_FILES.json').read_text(encoding='utf-8'))
    for row in changes['changed']:
        path=source/portable(row['path']); post=R6/portable(row['postImage'])
        check(filehash(path),row['beforeSha256'],row['path']+' before')
        check(filehash(post),row['afterSha256'],row['path']+' post')
        if row['category']=='product':
            patch=R6/portable(row['patch'])
            c=run(['git','-c','core.autocrlf=false','apply','--check',str(patch)],source)
            check(c['exit'],0,row['path']+' check')
            a=run(['git','-c','core.autocrlf=false','apply',str(patch)],source)
            check(a['exit'],0,row['path']+' apply')
            data['patches'].append({'path':row['path'],'patchSha256':filehash(patch),'check':c,'apply':a,'before':row['beforeSha256'],'after':filehash(path)})
        else: shutil.copyfile(post,path)
        check(filehash(path),row['afterSha256'],row['path']+' result')
    for row in changes['added']:
        path=source/portable(row['path']); patch=R6/portable(row['patch']); post=R6/portable(row['postImage'])
        if path.exists(): raise ValueError('added target exists '+str(path))
        c=run(['git','-c','core.autocrlf=false','apply','--check',str(patch)],source); check(c['exit'],0,row['path']+' check')
        a=run(['git','-c','core.autocrlf=false','apply',str(patch)],source); check(a['exit'],0,row['path']+' apply')
        check(filehash(path),row['sha256'],row['path']+' result'); check(filehash(post),row['sha256'],row['path']+' post')
        data['patches'].append({'path':row['path'],'patchSha256':filehash(patch),'check':c,'apply':a,'after':filehash(path)})
    asset=source/'app/assets/engine/lens-assets.tgz'; manifest=source/'app/assets/engine/lens-assets-manifest.json'
    m=json.loads(manifest.read_text(encoding='utf-8')); check(m['archiveSha256'],filehash(asset),'manifest archive')
    members={}
    with tarfile.open(asset,'r:gz') as t:
        for i in t:
            if not good_name(i.name) or not i.isfile() or not i.name.startswith('package/'): raise ValueError('unsafe lens '+i.name)
            key=i.name[len('package/'):]
            if key in members: raise ValueError('duplicate lens '+key)
            members[key]=sha(t.extractfile(i).read())
    check(members,m['files'],'lens manifest members')
    data['assetChecks']={'version':m['version'],'archiveSha256':filehash(asset),'manifestSha256':filehash(manifest),'members':len(members),'notices':{k:v for k,v in members.items() if k.startswith('notices/')},'nativeSha256':m['nativeSha256']}
    apk=R6/'artifacts/pipocket-ds2r4-debug.apk'
    with zipfile.ZipFile(apk) as z:
        check(z.testzip(),None,'apk zip test')
        names=z.namelist(); check(len(names),len(set(names)),'apk duplicates')
        if not all(good_name(n) for n in names): raise ValueError('unsafe APK name')
        for n in ['lens-assets.tgz','lens-assets-manifest.json','pi.tgz','npm.tgz','engine_manifest.json']:
            matches=[x for x in names if x.endswith('/assets/engine/'+n)]
            check(len(matches),1,'APK asset '+n)
            b=z.read(matches[0]); actual=sha(b); expected=filehash(source/'app/assets/engine'/n)
            check(actual,expected,'APK asset '+n); data['apk'][n]={'entry':matches[0],'sha256':actual}
        for n in ['libnode.so','libbash.so','libast_grep.so']:
            entry='lib/arm64-v8a/'+n; actual=sha(z.read(entry));
            path=source/'app/android/app/src/main/jniLibs/arm64-v8a'/n
            check(actual,filehash(path),'APK native '+n); data['apk'][n]={'entry':entry,'sha256':actual}
        kernel=z.read('assets/flutter_assets/kernel_blob.bin')
        data['apk']['kernel']={'sha256':sha(kernel),'bytes':len(kernel),'engineHeapNodeOptionsCount':kernel.count(b'engineHeapNodeOptions')}
    with zipfile.ZipFile(DS4) as z:
        check(z.testzip(),None,'DS4 ZIP'); ds4={i.filename:sha(z.read(i)) for i in z.infolist() if not i.is_dir()}
    with tarfile.open(DS5/'pi-asset17-provisional.tgz','r:gz') as t:
        files={i.name:sha(t.extractfile(i).read()) for i in t if i.isfile()}
    mappings=[]
    for name,digest in ds4.items():
        matches=[n for n,d in files.items() if n.endswith('/'+name) and d==digest]
        if not matches: raise ValueError('DS4 missing in asset17: '+name)
        mappings.append({'ds4':name,'asset17':matches})
    data['ds4']={'members':len(ds4),'matched':len(mappings),'mapping':mappings,'asset17IsProvisional':True}
    (OUT/'RESULTS.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'root':str(work),'patches':len(data['patches']),'lensMembers':len(members),'ds4Matched':len(mappings),'result':str(OUT/'RESULTS.json')}))
if __name__=='__main__': main()
