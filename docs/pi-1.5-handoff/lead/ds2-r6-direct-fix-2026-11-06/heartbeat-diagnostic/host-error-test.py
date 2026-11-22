import hashlib,json,os,pathlib,subprocess,time
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
root=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
home=root/'error-home';agent=root/'error-agent';cwd=root/'work';extension=out/'heartbeat.ts'
home.mkdir();agent.mkdir()
env={'SystemRoot':os.environ['SystemRoot'],'COMSPEC':os.environ.get('COMSPEC',r'C:\Windows\System32\cmd.exe'),
     'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows','PATHEXT':'.COM;.EXE;.BAT;.CMD',
     'HOME':str(home),'USERPROFILE':str(home),'APPDATA':str(root/'appdata'),'LOCALAPPDATA':str(root/'localappdata'),
     'PI_CODING_AGENT_DIR':str(agent),'PI_OFFLINE':'1','PI_TELEMETRY':'0',
     'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR']}
args=['D:/Programs/nodejs/node.exe',str(root/'pi-apk/dist/bundle/cli.js'),'--mode','rpc','--offline','--no-session',
      '--no-extensions','--no-mcp','--no-skills','--no-prompt-templates','--no-themes','--no-context-files',
      '--approve','--extension',str(extension)]
with (root/'error.stdout').open('wb') as o,(root/'error.stderr').open('wb') as e:
    p=subprocess.Popen(args,cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=o,stderr=e)
    try:
        deadline=time.monotonic()+40;target=None
        while time.monotonic()<deadline:
            files=[x for x in home.glob('probe-pi-heartbeat-*.jsonl') if x.is_file()]
            if files and 'session_start' in files[0].read_text(encoding='utf8'):target=files[0];break
            if p.poll() is not None:raise RuntimeError('pi exited before session_start')
            time.sleep(.05)
        if target is None:raise TimeoutError('session_start')
        backup=target.with_name(target.name+'.before');target.rename(backup);target.mkdir()
        error=target.with_name(target.name+'.errors.jsonl');deadline=time.monotonic()+8
        while time.monotonic()<deadline and not error.exists():time.sleep(.05)
        if not error.exists():raise TimeoutError('error log')
        p.stdin.close();p.wait(timeout=15)
    except BaseException:
        p.terminate()
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
        raise
rows=[json.loads(x) for x in error.read_text(encoding='utf8').splitlines() if x]
assert rows and rows[0]['kind']=='heartbeat' and rows[0]['pid']==p.pid
data={'exit':p.returncode,'pid':p.pid,'extensionSha256':hashlib.sha256(extension.read_bytes()).hexdigest(),
      'setup':'own HOME: rename diagnostic file and occupy its path with an empty directory',
      'target':str(target),'errorPath':str(error),'errorRows':rows,'stdout':(root/'error.stdout').read_text(encoding='utf8',errors='replace'),
      'stderr':(root/'error.stderr').read_text(encoding='utf8',errors='replace')}
(out/'HOST-ERROR-TEST.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'exit':p.returncode,'pid':p.pid,'errorRows':len(rows),'extensionSha256':data['extensionSha256']}))
