import hashlib,io,json,os,pathlib,subprocess,tarfile,time,uuid,zipfile
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
source=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('heartbeat-v2-'+uuid.uuid4().hex[:16]);root.mkdir()
with zipfile.ZipFile(source) as z:data=z.read('app/assets/engine/pi.tgz')
assert hashlib.sha256(data).hexdigest()=='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'
with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
    for m in t:
        p=pathlib.PurePosixPath(m.name)
        if p.is_absolute() or '..' in p.parts or m.issym() or m.islnk() or not (m.isfile() or m.isdir()):raise ValueError('unsafe member')
    t.extractall(root,filter='data')
for n in ['home','agent','work','appdata','localappdata']:(root/n).mkdir()
home=root/'home';managed=home/'pipocket-lens-assets';index=managed/'npm/node_modules/pi-lens/dist/index.js'
index.parent.mkdir(parents=True);index.write_text('// path probe only; not loaded',encoding='utf8')
extension=out/'heartbeat-v2.ts';args=['D:/Programs/nodejs/node.exe',str(root/'pi-apk/dist/bundle/cli.js'),'--mode','rpc',
 '--offline','--no-session','--no-extensions','--no-mcp','--no-skills','--no-prompt-templates','--no-themes','--no-context-files',
 '--approve','--extension',str(extension)]
env={'SystemRoot':os.environ['SystemRoot'],'COMSPEC':os.environ.get('COMSPEC',r'C:\Windows\System32\cmd.exe'),
 'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows','PATHEXT':'.COM;.EXE;.BAT;.CMD',
 'HOME':str(home),'USERPROFILE':str(home),'APPDATA':str(root/'appdata'),'LOCALAPPDATA':str(root/'localappdata'),
 'PI_CODING_AGENT_DIR':str(root/'agent'),'PI_OFFLINE':'1','PI_TELEMETRY':'0',
 'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR']}
with (root/'stdout').open('wb') as o,(root/'stderr').open('wb') as e:
    p=subprocess.Popen(args,cwd=root/'work',env=env,stdin=subprocess.PIPE,stdout=o,stderr=e)
    try:
        p.stdin.write(b'{"id":"host-v2","type":"get_state"}\n');p.stdin.flush();deadline=time.monotonic()+50
        while time.monotonic()<deadline:
            files=[x for x in home.glob('probe-pi-heartbeat-*.jsonl') if x.is_file()]
            if files:
                try:
                    rows=[json.loads(x) for x in files[0].read_text(encoding='utf8').splitlines() if x]
                    if any(x['kind']=='session_start' for x in rows) and sum(x['kind']=='heartbeat' for x in rows)>=2:break
                except (OSError,json.JSONDecodeError):pass
            if p.poll() is not None:raise RuntimeError('pi exited early')
            time.sleep(.1)
        else:raise TimeoutError('v2 heartbeat')
        p.stdin.close();p.wait(timeout=15)
    except BaseException:
        p.terminate()
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
        raise
rows=[json.loads(x) for x in files[0].read_text(encoding='utf8').splitlines() if x]
assert p.returncode==0 and [x['seq'] for x in rows]==list(range(1,len(rows)+1))
for row in rows:
    d=row['diagnostic'];assert row['pid']==p.pid and d['ppid']>0 and d['parentCmdlineStatus']=='not-android'
    assert pathlib.Path(d['execRealpath']).resolve()==pathlib.Path('D:/Programs/nodejs/node.exe').resolve()
    assert pathlib.Path(d['managedRootRealpath']).resolve()==managed.resolve()
    assert pathlib.Path(d['lensIndexRealpath']).resolve()==index.resolve()
assert any(x['kind']=='session_start' and isinstance(x['trust'],bool) for x in rows)
assert sum(x['kind']=='heartbeat' for x in rows)>=2
data={'root':str(root),'args':args,'pid':p.pid,'exit':p.returncode,'extensionSha256':hashlib.sha256(extension.read_bytes()).hexdigest(),
 'piAssetSha256':hashlib.sha256(data).hexdigest(),'rows':rows,'stdout':(root/'stdout').read_text(encoding='utf8',errors='replace'),
 'stderr':(root/'stderr').read_text(encoding='utf8',errors='replace'),
 'scope':'isolated HOME and no user configuration; managed path contains only a non-executed probe file; parent cmdline deliberately not read on Windows'}
(out/'HOST-V2-TEST.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'root':str(root),'pid':p.pid,'exit':p.returncode,'extensionSha256':data['extensionSha256'],'rows':len(rows)}))
