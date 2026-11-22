import hashlib,json,os,pathlib,subprocess,time
out=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06/heartbeat-diagnostic')
root=pathlib.Path(json.loads((out/'WORK-ROOT.json').read_text())['root'])
home=root/'home'; agent=root/'agent'; cwd=root/'work'; extension=out/'heartbeat.ts'
for name in ('appdata','localappdata'):(root/name).mkdir(exist_ok=True)
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
env={'SystemRoot':os.environ['SystemRoot'],'COMSPEC':os.environ.get('COMSPEC',r'C:\Windows\System32\cmd.exe'),
     'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows','PATHEXT':'.COM;.EXE;.BAT;.CMD',
     'HOME':str(home),'USERPROFILE':str(home),'APPDATA':str(root/'appdata'),'LOCALAPPDATA':str(root/'localappdata'),
     'PI_CODING_AGENT_DIR':str(agent),'PI_OFFLINE':'1','PI_TELEMETRY':'0',
     'TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR']}
args=['D:/Programs/nodejs/node.exe',str(root/'pi-apk/dist/bundle/cli.js'),'--mode','rpc','--offline','--no-session',
      '--no-extensions','--no-mcp','--no-skills','--no-prompt-templates','--no-themes','--no-context-files',
      '--approve','--extension',str(extension)]
stdout=root/'rpc.stdout';stderr=root/'rpc.stderr';started=time.monotonic()
with stdout.open('wb') as o,stderr.open('wb') as e:
    p=subprocess.Popen(args,cwd=cwd,env=env,stdin=subprocess.PIPE,stdout=o,stderr=e)
    try:
        p.stdin.write(b'{"id":"host-heartbeat","type":"get_state"}\n');p.stdin.flush()
        deadline=time.monotonic()+50
        while time.monotonic()<deadline:
            files=list(home.glob('probe-pi-heartbeat-*.jsonl'))
            if files:
                try:
                    rows=[json.loads(line) for line in files[0].read_text(encoding='utf8').splitlines() if line]
                    if any(x['kind']=='session_start' for x in rows) and sum(x['kind']=='heartbeat' for x in rows)>=2:break
                except (OSError,json.JSONDecodeError): pass
            if p.poll() is not None:raise RuntimeError('pi exited before heartbeat')
            time.sleep(.1)
        else:raise TimeoutError('session_start / heartbeat deadline')
        p.stdin.close();p.wait(timeout=15)
    except BaseException:
        p.terminate()
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:p.kill();p.wait(timeout=5)
        raise
files=list(home.glob('probe-pi-heartbeat-*.jsonl'));assert len(files)==1
rows=[json.loads(x) for x in files[0].read_text(encoding='utf8').splitlines() if x]
assert all(r['pid']==p.pid for r in rows)
assert [r['seq'] for r in rows]==list(range(1,len(rows)+1))
assert rows[0]['kind']=='module_init' and rows[0]['trust'] is None
assert any(r['kind']=='session_start' and isinstance(r['trust'],bool) for r in rows)
assert sum(r['kind']=='heartbeat' for r in rows)>=2
errors=list(home.glob('*.errors.jsonl'));assert not errors
run={'args':args,'cwd':str(cwd),'pid':p.pid,'exit':p.returncode,'durationSec':round(time.monotonic()-started,3),
     'extensionSha256':hashlib.sha256(extension.read_bytes()).hexdigest(),'piAssetSha256':'0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505',
     'heartbeat':str(files[0]),'rows':rows,'stdout':stdout.read_text(encoding='utf8',errors='replace'),
     'stderr':stderr.read_text(encoding='utf8',errors='replace'),'environmentKeys':sorted(env),'offline':True}
(out/'HOST-TEST.json').write_text(json.dumps(run,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'exit':p.returncode,'pid':p.pid,'extensionSha256':run['extensionSha256'],'rows':len(rows),'kinds':[r['kind'] for r in rows]}))
