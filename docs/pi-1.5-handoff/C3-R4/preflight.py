import json, os, pathlib, socket, subprocess, sys, tempfile
out=pathlib.Path(__file__).parent
root=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R4-'))
(out/'temp-path.txt').write_text(str(root),encoding='utf-8')
checks={}
for name,cmd in {'child':[sys.executable,'-c','print(12345)'],'dart':[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','--version'],'flutter':[r'F:\flutter-sdk\bin\flutter.bat','--version'],'adb':[r'D:\Android\sdk\platform-tools\adb.exe','devices','-l']}.items():
 try:
  p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
  checks[name]={'argv':cmd,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')}
 except Exception as e: checks[name]={'argv':cmd,'exception':repr(e)}
try:
 with socket.socket() as server:
  server.bind(('127.0.0.1',0)); server.listen(); server.settimeout(3)
  with socket.create_connection(server.getsockname(),timeout=3) as client:
   conn,_=server.accept()
   with conn: client.sendall(b'probe'); checks['loopback']={'sent':'probe','received':conn.recv(5).decode()}
except Exception as e: checks['loopback']={'exception':repr(e)}
(out/'preflight.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print(json.dumps({'temp':str(root),'checks':checks},indent=2))
