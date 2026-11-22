from run import *
a=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];r='/data/local/tmp/c1_protocol_20261105'
x=run('emu-guest-linker',a+['shell',f'/system/bin/arm64/linker64 --library-path {r}/assets {r}/node --version'],ROOT);print(x);print((OUT/'logs/emu-guest-linker.stdout').read_text());print((OUT/'logs/emu-guest-linker.stderr').read_text())
