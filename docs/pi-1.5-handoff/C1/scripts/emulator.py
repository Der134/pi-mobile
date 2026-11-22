from run import *
env=os.environ.copy();env['ANDROID_AVD_HOME']=str(ROOT/'avd');env['ANDROID_USER_HOME']=str(ROOT/'android-user');env['JAVA_HOME']='D:/Android/Android Studio/jbr'
if not Path(env['JAVA_HOME']).exists():
 for p in ['C:/Program Files/Android/Android Studio/jbr','D:/Program Files/Android/Android Studio/jbr','F:/Program Files/Android/Android Studio/jbr']:
  if Path(p).exists():env['JAVA_HOME']=p;break
print('java',env['JAVA_HOME'])
(ROOT/'avd').mkdir(exist_ok=True);(ROOT/'android-user').mkdir(exist_ok=True)
cmd=['cmd.exe','/c','D:/Android/sdk/cmdline-tools/latest/bin/avdmanager.bat','create','avd','-n','c1_protocol_20261105','-k','system-images;android-36;google_apis;x86_64','-p',str(ROOT/'avd/c1.avd')]
r=subprocess.run(cmd,input=b'no\n',env=env,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE);(OUT/'logs/avd-create.stdout').write_bytes(r.stdout);(OUT/'logs/avd-create.stderr').write_bytes(r.stderr);save('logs/avd-create.command.json',{'command':cmd,'cwd':str(ROOT),'exitCode':r.returncode});assert r.returncode==0
p=ROOT/'avd/c1.avd/config.ini';s=p.read_text();s+='\nhw.ramSize=4096\nvm.heapSize=512\nhw.lcd.width=1080\nhw.lcd.height=2400\n';p.write_text(s)
cmd=['D:/Android/sdk/emulator/emulator.exe','-avd','c1_protocol_20261105','-port','5594','-no-window','-no-audio','-no-snapshot','-gpu','swiftshader','-memory','4096']
o=(OUT/'logs/emulator.stdout').open('wb');e=(OUT/'logs/emulator.stderr').open('wb');proc=subprocess.Popen(cmd,env=env,cwd=ROOT,stdout=o,stderr=e,creationflags=subprocess.CREATE_NO_WINDOW);save('emulator-launch.json',{'command':cmd,'cwd':str(ROOT),'pid':proc.pid,'avdHome':env['ANDROID_AVD_HOME']});print('started',proc.pid)
