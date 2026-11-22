from run import *
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];remote='/data/local/tmp/c1_protocol_20261105'
for label,cmd in [('bridge-list','ls /system/bin/ndk* /system/bin/arm* /system/lib64/arm64*'),('bridge-direct',f'LD_LIBRARY_PATH={remote}/assets /system/bin/ndk_translation_program_runner_binfmt_misc_arm64 {remote}/node --version'),('bridge-env',f'NATIVE_BRIDGE_RUNTIME_LD_LIBRARY_PATH={remote}/assets LD_LIBRARY_PATH={remote}/assets {remote}/node --version')]:
 r=run('emu-'+label,adb+['shell',cmd],ROOT);print(label,r['exitCode']);print((OUT/'logs'/('emu-'+label+'.stdout')).read_text(encoding='utf-8')[-600:]);print((OUT/'logs'/('emu-'+label+'.stderr')).read_text(encoding='utf-8')[-600:])
