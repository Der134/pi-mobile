import json, pathlib, subprocess
root=pathlib.Path(r'F:\workspace\pi-mobile')
logs=root/'docs/pi-1.5-handoff/C2/logs'
commands=[['adb','devices','-l'],['adb','nodaemon','server']]
records=[]
for i,args in enumerate(commands):
 try:
  p=subprocess.run(args,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=8)
  code=p.returncode; out=p.stdout; err=p.stderr; timed_out=False
 except subprocess.TimeoutExpired as e:
  code=None;out=e.stdout or b'';err=e.stderr or b'';timed_out=True
 (logs/f'adb-{i}.stdout').write_bytes(out)
 (logs/f'adb-{i}.stderr').write_bytes(err)
 records.append({'cwd':str(root),'argv':args,'exit':code,'timeout':timed_out})
(logs/'adb-commands.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps(records))
