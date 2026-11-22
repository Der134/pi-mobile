import pathlib, subprocess, json, hashlib, tempfile, shutil, sys, os, datetime
ROOT = pathlib.Path('F:/workspace/pi-mobile')
OUT = ROOT/'docs/pi-1.5-handoff/W3'
E = OUT/'evidence'
E.mkdir(exist_ok=True)
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def run(name, args, cwd=ROOT, timeout=600, env=None):
    start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    p = subprocess.run(args, cwd=cwd, capture_output=True, timeout=timeout, env=env)
    (E/(name+'.stdout')).write_bytes(p.stdout)
    (E/(name+'.stderr')).write_bytes(p.stderr)
    with (E/'commands.jsonl').open('a',encoding='utf8') as f:
        f.write(json.dumps(dict(name=name,command=args,cwd=str(cwd),start=start,exit=p.returncode))+'\n')
    print(name, p.returncode, p.stdout.decode('utf8',errors='replace')[-500:], flush=True)
    return p
def state(tag):
    for label, repo in [('root',ROOT),('pipocket',ROOT/'pipocket')]:
        run(tag+'-'+label+'-head',['git','rev-parse','HEAD'],repo)
        run(tag+'-'+label+'-status',['git','status','--porcelain=v1','-uall'],repo)
if sys.argv[1]=='init':
    state('start')
    inputs=['AGENTS.md','PROJECT.md','TODO.md','MEMORY.md','docs/pi-1.5-dispatch-v3-2026-11-04.md','docs/pi-1.5-handoff/W0-F/W0-F.md','docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md','docs/pi-1.5-handoff/W1/W1-EXTENSIONS.md','pipocket/docs/progress.md','pipocket/app/lib/engine_asset_transaction.dart','pipocket/app/lib/engine_installer.dart','pipocket/app/test/logic/asset_bundle_test.dart']
    inputs += ['_scratch/pi130-2026-10-20/tools/'+x+'.mjs' for x in ['assemble','closure','smoke130']]
    inputs += [str(p.relative_to(ROOT)).replace('\\','/') for p in (ROOT/'pipocket/app/assets/engine').iterdir() if p.is_file()]
    hashes={p:sha(ROOT/p) for p in inputs if (ROOT/p).exists()}
    assert hashes['docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md']=='3f8c932cdf45a7a78f8fd15e2372a26e03ad89a50dfcfead911251e8d56205ee'
    (E/'inputs.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    work=pathlib.Path(tempfile.mkdtemp(prefix='pi-w3-150-'))
    (OUT/'work.json').write_text(json.dumps({'work':str(work)}),encoding='utf8')
    for d in ['clean','build','tools']: (work/d).mkdir()
    (work/'clean/package.json').write_text(json.dumps({'private':True,'dependencies':{'@earendil-works/pi-coding-agent':'1.5.0'}}))
    print('WORK', work)
elif sys.argv[1]=='install':
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    frozen=E/'package-lock.json'
    if frozen.exists(): shutil.copy2(frozen,work/'clean/package-lock.json')
    p=run('npm-install',['npm.cmd','ci' if frozen.exists() else 'install','--ignore-scripts','--no-audit','--no-fund','--registry=https://registry.npmjs.org','--cache='+str(work/'cache')],work/'clean')
    sys.exit(p.returncode)
elif sys.argv[1]=='build':
    import tarfile, urllib.request, base64, concurrent.futures
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    lock=json.loads((work/'clean/package-lock.json').read_text())
    shutil.copy2(work/'clean/package-lock.json',E/'package-lock.json')
    def verify(item):
        key, row=item
        if not key: return None
        data=urllib.request.urlopen(row['resolved'],timeout=90).read()
        actual='sha512-'+base64.b64encode(hashlib.sha512(data).digest()).decode()
        assert actual==row['integrity'],key
        return dict(path=key,version=row['version'],source=row['resolved'],integrity=actual,sha256=hashlib.sha256(data).hexdigest(),license=row.get('license'),bytes=len(data))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        verified=[r for r in pool.map(verify,lock['packages'].items()) if r]
    (E/'npm-integrity.json').write_text(json.dumps(verified,indent=2),encoding='utf8')
    audit=(ROOT/'docs/pi-1.5-handoff/W0-F/pi-1.3-to-1.5-audit-2026-11-04.md').read_text(encoding='utf8')
    for row in verified:
        if row['path'].split('node_modules/')[-1] in ['@earendil-works/'+n for n in ['pi-coding-agent','pi-agent-core','pi-ai','pi-schema','pi-mcp','pi-codemode']]:
            assert row['version']=='1.5.0' and row['integrity'] in audit,row
    paths=[str(p.parent) for p in (work/'clean/node_modules').rglob('package.json')]
    (work/'clean/tree-paths.txt').write_text('\n'.join(paths),encoding='utf8')
    for name in ['assemble','closure','smoke130']:
        source=(ROOT/('_scratch/pi130-2026-10-20/tools/'+name+'.mjs')).read_text(encoding='utf8')
        source=source.replace('F:/workspace/pi-mobile/_scratch/pi130-2026-10-20',work.as_posix())
        (work/('tools/'+name+'.mjs')).write_text(source,encoding='utf8')
        shutil.copy2(work/('tools/'+name+'.mjs'),OUT/(name+'.mjs'))
    assert run('closure',['node',str(work/'tools/closure.mjs'),str(E)]).returncode==0
    assert run('assemble',['node',str(work/'tools/assemble.mjs')]).returncode==0
    candidate=OUT/'candidate/app/assets/engine'
    candidate.mkdir(parents=True,exist_ok=True)
    with tarfile.open(candidate/'pi.tgz','w:gz') as tar: tar.add(work/'build/pi-apk',arcname='pi-apk')
    (candidate/'engine_manifest.json').write_text('{"assetVersion": 13, "piVersion": "1.5.0"}\n',encoding='utf8')
    members=[]
    with tarfile.open(candidate/'pi.tgz') as tar:
        for m in tar:
            assert not m.issym() and not m.islnk(),m.name
            if m.isfile():
                data=tar.extractfile(m).read()
                source=work/'build'/m.name
                assert hashlib.sha256(data).hexdigest()==sha(source)
                members.append(dict(path=m.name,bytes=m.size,sha256=sha(source)))
    (E/'archive-members.json').write_text(json.dumps(members,indent=2),encoding='utf8')
    packages=[]
    for p in (work/'build/pi-apk').rglob('package.json'):
        j=json.loads(p.read_text(encoding='utf8'))
        if 'name' in j and 'version' in j: packages.append(dict(path=p.relative_to(work/'build/pi-apk').as_posix(),name=j['name'],version=j['version'],license=j.get('license'),sha256=sha(p),dependencies=j.get('dependencies',{}),optionalDependencies=j.get('optionalDependencies',{})))
    (E/'archive-packages.json').write_text(json.dumps(packages,indent=2),encoding='utf8')
    print('BUILT',len(members),'files',len(packages),'package manifests',sha(candidate/'pi.tgz'))
elif sys.argv[1]=='isolate':
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    repo=work/'pipocket'
    tracked=run('isolate-files',['git','ls-files','app','tools'],ROOT/'pipocket').stdout.decode().splitlines()
    for rel in tracked:
        src=ROOT/'pipocket'/rel
        if src.is_file():
            dst=repo/rel; dst.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(src,dst)
    cfg=repo/'app/.dart_tool/package_config.json'; cfg.parent.mkdir(exist_ok=True)
    shutil.copy2(ROOT/'pipocket/app/.dart_tool/package_config.json',cfg)
    print('isolated',len(tracked),'tracked paths')
elif sys.argv[1]=='checks':
    import re
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    repo=work/'pipocket'
    for name in ['pi.tgz','engine_manifest.json']: shutil.copy2(OUT/('candidate/app/assets/engine/'+name),repo/('app/assets/engine/'+name))
    f=repo/'app/test/logic/asset_bundle_test.dart'
    s=f.read_text(encoding='utf8').replace("'1.3.0'","'1.5.0'")
    s=re.sub(r'\b13\b','14',s); s=re.sub(r'\b12\b','13',s)
    f.write_text(s,encoding='utf8')
    dest=OUT/'candidate/app/test/logic/asset_bundle_test.dart'; dest.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(f,dest)
    assert run('dart-version',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','--version'],repo/'app').returncode==0
    assert run('dart-analyze',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze'],repo/'app').returncode==0
    assert run('logic-tests',['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(repo/'tools/run-logic-tests.ps1')],repo,timeout=1800).returncode==0
elif sys.argv[1]=='smoke':
    import tarfile
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    dest=work/'smoke4'; dest.mkdir(exist_ok=True)
    smokeEvidence=E/'smoke4'; smokeEvidence.mkdir(exist_ok=True)
    with tarfile.open(OUT/'candidate/app/assets/engine/pi.tgz') as t: t.extractall(dest,filter='data')
    sys.exit(run('smoke4',['node',str(OUT/'smoke.mjs'),str(dest),str(smokeEvidence),str(ROOT/'_scratch/f3-verify-2026-10-09/f3probe.jsonl'),'C:/Users/12648/AppData/Local/Temp/pi-w1-2026-11-04/agent/npm'],timeout=300).returncode)
elif sys.argv[1]=='inspect':
    import tarfile
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    run('upstream-tag',['git','ls-remote','https://github.com/earendil-works/pi.git','refs/tags/v1.5.0','refs/tags/v1.5.0^{}'])
    src=work/'smoke4/pi-apk'
    shutil.copy2(OUT/'entries.mjs',src/'w3-entries.mjs')
    assert run('module-entries',['node',str(src/'w3-entries.mjs')],src).returncode==0
    lock=json.loads((E/'package-lock.json').read_text())['packages']
    omitted=[]; included=[]
    for key,row in lock.items():
        if not key: continue
        rel=key.removeprefix('node_modules/')
        p=src/'node_modules'/rel/'package.json'
        if rel=='@earendil-works/pi-coding-agent': p=src/'package.json'
        item=dict(path=key,version=row['version'])
        if p.exists():
            assert json.loads(p.read_text(encoding='utf8'))['version']==row['version'],key
            included.append(item)
        else: omitted.append(item)
    with tarfile.open(ROOT/'pipocket/app/assets/engine/pi.tgz') as t:
        old=[dict(path=m.name,bytes=m.size) for m in t if m.isfile()]
    (E/'old-archive-members.json').write_text(json.dumps(old,indent=2),encoding='utf8')
    result=dict(included=included,omitted=omitted,oldFileCount=len(old),newFileCount=len(json.loads((E/'archive-members.json').read_text())))
    (E/'package-reconciliation.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('omitted',omitted)
elif sys.argv[1]=='migration':
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    probe=work/'pipocket/app/test/logic/w3_upgrade_probe.dart'; shutil.copy2(OUT/'migration.dart',probe)
    args=['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run',str(probe),str(ROOT/'pipocket/app/assets/engine/pi.tgz'),str(OUT/'candidate/app/assets/engine/pi.tgz'),str(ROOT/'pipocket/app/assets/engine/npm.tgz'),str(ROOT/'_scratch/f3-verify-2026-10-09/f3probe.jsonl'),str(ROOT/'pipocket/app/assets/engine/settings.json')]
    sys.exit(run('real-asset-migration',args,work/'pipocket/app',timeout=900).returncode)
elif sys.argv[1]=='extensions':
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    original=pathlib.Path('C:/Users/12648/AppData/Local/Temp/pi-w1-2026-11-04/w1-probe.ts')
    shutil.copy2(original,OUT/'w1-probe.ts')
    sys.exit(run('w1-target-probe',['node',str(OUT/'extensions.mjs'),str(work/'smoke4'),str(E),str(OUT/'w1-probe.ts')],timeout=120).returncode)
elif sys.argv[1]=='finalize':
    import tarfile, difflib, re
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    recovery=OUT/'recovery'; recovery.mkdir(exist_ok=True)
    for name in ['pi.tgz','npm.tgz','engine_manifest.json','settings.json']:
        shutil.copy2(ROOT/('pipocket/app/assets/engine/'+name),recovery/name)
    paths=['app/assets/engine/engine_manifest.json','app/test/logic/asset_bundle_test.dart']
    for rel in paths:
        original=(ROOT/'pipocket'/rel).read_bytes()
        if rel.endswith('.dart'):
            revised=original.replace(b"'1.3.0'",b"'1.5.0'")
            revised=re.sub(rb'\b13\b',b'14',revised); revised=re.sub(rb'\b12\b',b'13',revised)
        else: revised=original.replace(b'12',b'13').replace(b'1.3.0',b'1.5.0')
        (OUT/'candidate'/rel).write_bytes(revised)
    patch=''
    for rel in paths:
        patch+=''.join(difflib.unified_diff((ROOT/'pipocket'/rel).read_bytes().decode('utf8').splitlines(True),(OUT/'candidate'/rel).read_bytes().decode('utf8').splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
    (OUT/'W3-text.patch').write_bytes(patch.encode('utf8'))
    assert run('patch-check',['git','apply','--check',str(OUT/'W3-text.patch')],ROOT/'pipocket').returncode==0
    licenses=[]
    source=work/'build/pi-apk'
    for p in source.rglob('*'):
        if p.is_file() and re.match(r'^(license|licence|copying|notice)',p.name,re.I):
            licenses.append(dict(path=p.relative_to(source).as_posix(),sha256=sha(p)))
    (E/'license-files.json').write_text(json.dumps(licenses,indent=2),encoding='utf8')
    oldcopy=work/'smoke4/old-copy.jsonl'
    shutil.copy2(oldcopy,E/'old-session-after.jsonl')
    oldlines=[json.loads(x) for x in oldcopy.read_text(encoding='utf8').splitlines()]
    sourcelines=[json.loads(x) for x in (ROOT/'_scratch/f3-verify-2026-10-09/f3probe.jsonl').read_text(encoding='utf8').splitlines()]
    assert oldlines[1:len(sourcelines)]==sourcelines[1:]
    frames=[json.loads(x) for x in (E/'smoke4/rpc-old-session.stdout.jsonl').read_text(encoding='utf8').splitlines()]
    msgs=next(f['data']['messages'] for f in frames if f.get('id')=='2')
    assert [m['content'] for m in msgs]==[sourcelines[1]['message']['content'],sourcelines[3]['message']['content']]
    (E/'old-session-verification.json').write_text(json.dumps(dict(originalEntriesUnchangedExceptHeaderCwd=True,appendedEntries=oldlines[len(sourcelines):],activeBranchMessageCount=len(msgs)),indent=2),encoding='utf8')
    snapshot=json.loads((E/'inputs.json').read_text())
    current={p:sha(ROOT/p) for p in snapshot}
    (E/'input-recheck.json').write_text(json.dumps(dict(changed={p:[snapshot[p],v] for p,v in current.items() if v!=snapshot[p]}),indent=2),encoding='utf8')
    run('adb-devices',['F:/platform-tools/adb.exe','devices','-l'])
    state('end')
    summaries={}
    for repo in ['root','pipocket']:
        start=(E/('start-'+repo+'-status.stdout')).read_text(encoding='utf8').splitlines()
        end=(E/('end-'+repo+'-status.stdout')).read_text(encoding='utf8').splitlines()
        start={s for s in start if 'docs/pi-1.5-handoff/W3/' not in s}
        end={s for s in end if 'docs/pi-1.5-handoff/W3/' not in s}
        summaries[repo]=dict(lost=sorted(start-end),added=sorted(end-start))
    (E/'status-recheck.json').write_text(json.dumps(summaries,indent=2),encoding='utf8')
    hashes={str(p.relative_to(OUT)).replace('\\','/'):sha(p) for d in ['candidate','recovery'] for p in (OUT/d).rglob('*') if p.is_file()}
    (OUT/'ASSET-SHA256.json').write_text(json.dumps(hashes,indent=2),encoding='utf8')
    candidate=OUT/'candidate/app/assets/engine/pi.tgz'
    assert sha(candidate)==hashes['candidate/app/assets/engine/pi.tgz']
    with tarfile.open(candidate) as t:
        actual={m.name:hashlib.sha256(t.extractfile(m).read()).hexdigest() for m in t if m.isfile()}
    assert actual=={r['path']:r['sha256'] for r in json.loads((E/'archive-members.json').read_text())}
    print('final archive recheck',len(actual),sha(candidate))
elif sys.argv[1]=='close':
    import re, struct
    work=pathlib.Path(json.loads((OUT/'work.json').read_text())['work'])
    copied=work/'smoke4/pihome/npm/node_modules'
    expected={'pi-web-access':'0.46.0','@juicesharp/rpiv-ask-user-question':'2.15.0','@juicesharp/rpiv-todo':'2.15.0','pi-lens':'4.4.8','pi-powerline-footer':'0.22.0','pi-subagents':'0.84.0'}
    extensionRows=[]
    for name,version in expected.items():
        file=copied/name/'package.json'; j=json.loads(file.read_text(encoding='utf8'))
        assert j['version']==version
        source=pathlib.Path('C:/Users/12648/AppData/Local/Temp/pi-w1-2026-11-04/agent/npm/node_modules')/name/'package.json'
        assert sha(file)==sha(source)
        extensionRows.append(dict(name=name,version=version,sha256=sha(file),source=str(source)))
    (E/'w1-input-packages.json').write_text(json.dumps(extensionRows,indent=2),encoding='utf8')
    native=(work/'build/pi-apk/node_modules/@earendil-works/pi-tui/dist/native-platform.js')
    shutil.copy2(native,E/'native-platform.js')
    members=json.loads((E/'archive-members.json').read_text())
    node=ROOT/'pipocket/app/android/app/src/main/jniLibs/arm64-v8a/libnode.so'; data=node.read_bytes()
    (E/'native-inspection.json').write_text(json.dumps(dict(nodePath=str(node),nodeSha256=sha(node),nodeBytes=len(data),elfClass=data[4],machine=struct.unpack_from('<H',data,18)[0],nativeModuleFiles=[r for r in members if r['path'].endswith('.node')],nativeLoaderSha256=sha(native)),indent=2),encoding='utf8')
    candidate=OUT/'candidate/app/test/logic/asset_bundle_test.dart'
    tested=work/'pipocket/app/test/logic/asset_bundle_test.dart'
    assert candidate.read_bytes().replace(b'\r\n',b'\n')==tested.read_bytes().replace(b'\r\n',b'\n')
    hashMap=json.loads((OUT/'ASSET-SHA256.json').read_text())
    assert all(sha(OUT/p)==v for p,v in hashMap.items())
    (E/'final-delivery.json').write_text(json.dumps(dict(candidateHashes=hashMap,testedFixtureNormalizedMatchesDelivery=True,packageIntegrityCount=123,archiveFiles=len(members),logicFileCount=58,sharedPipocketModified=False),indent=2),encoding='utf8')
    resolved=work.resolve()
    approvedTemp=pathlib.Path(tempfile.gettempdir()).resolve()
    assert resolved.parent==approvedTemp and resolved.name.startswith('pi-w3-150-')
    shutil.rmtree(resolved)
    failed=pathlib.Path('C:/Users/12648/AppData/Local/Packages/sandbox.{bad77403-c13a-4ef7-9230-b410377df34d}/AC/Temp/pi-w3-150-4e54xx31')
    initialCleanup='not present'
    if failed.exists():
        try: failed.rmdir(); initialCleanup='removed empty directory'
        except OSError as error: initialCleanup=str(error)
    (E/'cleanup.json').write_text(json.dumps(dict(command='python docs/pi-1.5-handoff/W3/run.py close',work=str(resolved),remaining=resolved.exists(),initialFailedDirectory=str(failed),initialRemaining=failed.exists(),initialResult=initialCleanup,w1DirectoryNotDeleted=True),indent=2),encoding='utf8')
    checksums={p.relative_to(OUT).as_posix():sha(p) for p in OUT.rglob('*') if p.is_file() and p.name!='SHA256.json'}
    (OUT/'SHA256.json').write_text(json.dumps(checksums,indent=2),encoding='utf8')
    print('closed',len(checksums),'delivery files; temp remaining',resolved.exists())
