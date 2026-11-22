import sys,os,pathlib,json,hashlib,subprocess,shutil,re
packet=pathlib.Path(__file__).resolve().parents[1];root=pathlib.Path(sys.argv[1]).resolve();assert not root.exists();assert pathlib.Path(os.environ['TEMP']).resolve() in root.parents
for x in json.loads((packet/'SHA256.json').read_text()):assert hashlib.sha256((packet/x['path']).read_bytes()).hexdigest()==x['sha256'],x['path']
root.mkdir();(root/'delivery').mkdir()
for name in ['init.py','preflight.mjs','run-new.py','diagnostic-lifetime.mjs','schema-boundaries.mjs','html-cdp.mjs']:shutil.copyfile(packet/'scripts'/name,root/name)
env={k:v for k,v in os.environ.items() if not re.search('API_KEY|TOKEN|SECRET|CREDENTIAL',k,re.I)}
for args in [['node',root/'preflight.mjs'],[sys.executable,'-X','utf8',root/'init.py'],[sys.executable,'-X','utf8',root/'run-new.py'],['node',root/'html-cdp.mjs']]:
 p=subprocess.run(list(map(str,args)),env=env,cwd=root,timeout=240);assert p.returncode==0,args
print('new evidence root:',root,'archive and verify before cleanup')
