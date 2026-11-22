from run import *
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594']
for label,remote in [('runner','/system/bin/ndk_translation_program_runner_binfmt_misc_arm64'),('bridge','/system/lib64/libndk_translation.so')]:
 p=ROOT/(label+'.bin');r=run('pull-'+label,adb+['pull',remote,str(p)],ROOT);print(label,r['exitCode'])
 if p.exists():
  import re
  strings=[x.decode('ascii') for x in re.findall(rb'[ -~]{6,}',p.read_bytes()) if b'LIBRARY_PATH' in x or b'LD_PRELOAD' in x];print(strings);save('android-bridge-'+label+'.json',{'source':remote,'sha256':digest(p),'strings':strings})
