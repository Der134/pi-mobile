import hashlib,json,os,pathlib,subprocess,tarfile,uuid
base=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds2-r6-direct-fix-2026-11-06')
asset=pathlib.Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app/assets/engine/pi.tgz')
assert hashlib.sha256(asset.read_bytes()).hexdigest()=='0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505'
root=pathlib.Path(os.environ['PI_ANDROID_WORKSPACE_ROOT'])/('jiti-inspect-'+uuid.uuid4().hex);root.mkdir()
with tarfile.open(asset,'r:gz') as t:
 for m in t:
  if m.isfile() and m.name.startswith('pi-apk/node_modules/jiti/'):
   rel=pathlib.PurePosixPath(m.name).relative_to('pi-apk/node_modules/jiti'); assert '..' not in rel.parts
   p=root/pathlib.Path(*rel.parts);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(t.extractfile(m).read())
driver=root/'probe.cjs';driver.write_text("const j=require('./lib/jiti.cjs'); const t=require('./dist/babel.cjs');console.log(JSON.stringify({j:typeof j,jkeys:Object.keys(j),babel:typeof t,bkeys:Object.keys(t)}));")
home=root/'home';home.mkdir()
env={'SystemRoot':os.environ['SystemRoot'],'HOME':str(home),'USERPROFILE':str(home),'APPDATA':str(home),'LOCALAPPDATA':str(home),'PI_CODING_AGENT_DIR':str(home),'PI_OFFLINE':'1','TEMP':os.environ['TEMP'],'TMP':os.environ['TMP'],'TMPDIR':os.environ['TMPDIR'],'PATH':r'D:\Programs\nodejs;C:\Windows\System32;C:\Windows'}
p=subprocess.run(['D:/Programs/nodejs/node.exe',str(driver)],env=env,cwd=root,capture_output=True,text=True,encoding='utf8',errors='replace',timeout=30)
result={'root':str(root),'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
(base/'heartbeat-diagnostic/JITI-INSPECT.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result,indent=2))
