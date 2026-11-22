import hashlib,json,os,pathlib,subprocess,uuid
here=pathlib.Path(__file__).parent
assert os.environ['TEMP'].lower()==r'd:\piandroidtemp\temp'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('spawn-preload-v2-'+uuid.uuid4().hex);root.mkdir()
home=root/'home';home.mkdir()
env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'APPDATA':str(home),'LOCALAPPDATA':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1','TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows'}
results={}
for test in ['host-test.cjs','host-v2-test.cjs']:
    subroot=root/test;subroot.mkdir()
    p=subprocess.run(['D:/Programs/nodejs/node.exe',str(here/test),str(subroot)],cwd=root,env=env,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=40)
    results[test]={'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    assert p.returncode==0,(test,p.stdout,p.stderr)
    assert json.loads(p.stdout)['pass'] is True
inputs={name:hashlib.sha256((here/name).read_bytes()).hexdigest() for name in ['preload.cjs','trace-core.cjs','host-test.cjs','host-v2-test.cjs','run_host.py']}
out={'taskRoot':str(root),'inputs':inputs,'tests':results,'scope':'Windows host; Android ownership and real device not exercised'}
(here/'HOST-TEST.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False))
