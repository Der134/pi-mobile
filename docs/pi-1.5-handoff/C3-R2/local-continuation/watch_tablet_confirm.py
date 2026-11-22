import pathlib,subprocess,time
out=pathlib.Path(__file__).parent
evidence=out/'tablet-install-confirmed';evidence.mkdir(exist_ok=False)
base=[r'D:\Android\sdk\platform-tools\adb.exe','-s','02888C1205441540']
end=time.time()+100
while time.time()<end:
 p=subprocess.run(base+['shell','dumpsys','window'],capture_output=True,timeout=15)
 focus=p.stdout.decode('utf8','replace')
 if 'mCurrentFocus=' in focus and 'AdbInstallActivity' in focus:
  r=subprocess.run(['python',str(out/'confirm_tablet_install_current.py')],capture_output=True,text=True,encoding='utf8',errors='replace')
  (evidence/'confirmation.log').write_text('exit='+str(r.returncode)+'\n'+r.stdout+r.stderr,encoding='utf8')
  print('confirmation exit',r.returncode,r.stdout,r.stderr,flush=True)
  raise SystemExit(r.returncode)
 time.sleep(.35)
(evidence/'confirmation.log').write_text('prompt not observed',encoding='utf8')
raise SystemExit(1)
