from run import *
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594']
for name,args in [('emu-dir',['shell','mkdir','-p','/data/local/tmp/c1_protocol_20261105']),('emu-node-push',['push',str(ROOT/'baseline/app/android/app/src/main/jniLibs/arm64-v8a/libnode.so'),'/data/local/tmp/c1_protocol_20261105/node']),('emu-node-mode',['shell','chmod','700','/data/local/tmp/c1_protocol_20261105/node']),('emu-node-version',['shell','/data/local/tmp/c1_protocol_20261105/node','--version'])]:
 r=run(name,adb+args,ROOT,timeout=180);print(name,r['exitCode']);
 if r['exitCode']!=0:print((OUT/'logs'/f'{name}.stderr').read_text(encoding='utf-8'));break
