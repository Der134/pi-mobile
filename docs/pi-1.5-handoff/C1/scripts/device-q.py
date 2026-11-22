from run import *
adb=['D:/Android/sdk/platform-tools/adb.exe','-s','emulator-5594'];remote='/data/local/tmp/c1_protocol_20261105'
r=run('emu-libs-push',adb+['push',str(ROOT/'baseline/app/assets/engine'),remote+'/assets'],ROOT,timeout=180);assert r['exitCode']==0
r=run('emu-node-version-libs',adb+['shell',f'LD_LIBRARY_PATH={remote}/assets {remote}/node --version'],ROOT);print(r);print((OUT/'logs/emu-node-version-libs.stdout').read_text());print((OUT/'logs/emu-node-version-libs.stderr').read_text())
if r['exitCode']!=0:sys.exit(1)
for name,args in [('emu-runtime-dirs',['shell',f'mkdir -p {remote}/engine150 {remote}/runtime/home {remote}/runtime/agent {remote}/runtime/cwd {remote}/runtime/tmp {remote}/delivery']),('emu-unpack',['shell',f'cd {remote}/engine150 && tar -xzf {remote}/assets/pi.tgz']),('emu-q-push',['push',str(ROOT/'q.mjs'),remote+'/q.mjs'])]:
 r=run(name,adb+args,ROOT,timeout=180);assert r['exitCode']==0
cmd=f'cd {remote}/runtime/cwd && HOME={remote}/runtime/home TMPDIR={remote}/runtime/tmp PI_CODING_AGENT_DIR={remote}/runtime/agent PI_OFFLINE=1 C1_ROOT={remote} LD_LIBRARY_PATH={remote}/assets OPENSSL_CONF=/dev/null {remote}/node {remote}/q.mjs'
r=run('emu-q-v3',adb+['shell',cmd],ROOT,timeout=600);print(r)
r=run('emu-q-pull',adb+['pull',remote+'/delivery/q-v3',str(OUT/'android-q-v3')],ROOT,timeout=180);print(r)
