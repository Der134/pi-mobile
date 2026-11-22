from run import *
a=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];r='/data/local/tmp/c1_protocol_20261105'
cmd=f'LD_LIBRARY_PATH={r}/assets /system/bin/ndk_translation_program_runner_binfmt_misc_arm64 {r}/node {r}/node --version'
x=run('emu-bridge-direct-argv',a+['shell',cmd],ROOT);print(x);print((OUT/'logs/emu-bridge-direct-argv.stdout').read_text());print((OUT/'logs/emu-bridge-direct-argv.stderr').read_text())
