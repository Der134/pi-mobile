from run import *
a=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];r='/data/local/tmp/c1_protocol_20261105'
for name,cmd in [('emu-guest-linker-env',f'LD_LIBRARY_PATH={r}/assets /system/bin/arm64/linker64 {r}/node --version'),('emu-assets-ls',f'ls -la {r}/assets; getprop ro.build.version.release; getprop ro.product.cpu.abilist')]:
 x=run(name,a+['shell',cmd],ROOT);print(x);print((OUT/f'logs/{name}.stdout').read_text());print((OUT/f'logs/{name}.stderr').read_text())
