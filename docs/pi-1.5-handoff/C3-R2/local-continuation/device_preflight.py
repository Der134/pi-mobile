import subprocess,json,pathlib
out=pathlib.Path(__file__).parent
adb=r'D:\Android\sdk\platform-tools\adb.exe'
cmds={'version':[adb,'version'],'devices':[adb,'devices','-l']}
for label,serial in [('phone','3B1647011PA00000'),('tablet','02888C1205441540')]:
 cmds[label+'_debug']=[adb,'-s',serial,'shell','pm','list','packages','com.pipocket.pipoc.debug']
 cmds[label+'_ime']=[adb,'-s',serial,'shell','settings','get','secure','default_input_method']
data={}
for name,cmd in cmds.items():
 try:
  p=subprocess.run(cmd,capture_output=True,text=True,timeout=15,encoding='utf-8',errors='replace')
  data[name]={'argv':cmd,'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
 except Exception as e:data[name]={'error':repr(e)}
(out/'device-preflight-final.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding='utf8')
print(json.dumps(data,ensure_ascii=False))
