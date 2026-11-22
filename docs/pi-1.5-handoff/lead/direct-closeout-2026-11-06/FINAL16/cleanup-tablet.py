from pathlib import Path
import json
import re
import subprocess

out=Path(__file__).resolve().parent/'tablet'
fix=json.loads((out/'FIXTURE.json').read_text())
adb='D:/Android/sdk/platform-tools/adb.exe'
pkg,serial=fix['package'],fix['serial']
assert pkg=='com.pipocket.pipoc.lead.debug'
records=[]
def run(tail,allowed=(0,)):
    argv=[adb,'-s',serial,*tail]
    p=subprocess.run(argv,capture_output=True,timeout=90)
    records.append({'argv':argv,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
    (out/'CLEANUP-COMMANDS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
    assert p.returncode in allowed,p.stderr
    return p.stdout.decode().strip()
owner=json.loads(run(['exec-out','run-as',pkg,'cat','files/probe-engine16-owner.json']))
assert owner['owner']=='leader-direct-closeout-2026-11-06' and owner['serial']==serial
assert owner['apkSha256']==json.loads((out/'INSTALL.json').read_text())['installedSha256']
remote=fix['transferOwner']['remoteRoot']
assert re.fullmatch(r'/data/local/tmp/probe-engine16-[a-f0-9]{32}',remote)
remote_owner=json.loads(run(['shell','cat',remote+'/probe-engine16-owner.json']))
assert remote_owner==owner
names=run(['shell','ls','-1',remote]).splitlines()
expected={'probe-transport.bin','probe-engine16.ts','image.png','settings.json','engine_args.json','probe-engine16-owner.json'}
assert set(names)==expected
for name in sorted(expected): run(['shell','rm',remote+'/'+name])
run(['shell','rmdir',remote])
assert not run(['shell','ls',remote],allowed=(1,2))
reverse=run(['reverse','--list'])
assert 'tcp:18886 tcp:18886' in reverse
run(['reverse','--remove','tcp:18886'])
assert 'tcp:18886' not in run(['reverse','--list'])
vm=json.loads((out/'VM-FORWARD.json').read_text())
forward=run(['forward','--list'])
assert f"{serial} tcp:{vm['localPort']} tcp:{vm['remotePort']}" in forward
run(['forward','--remove','tcp:'+str(vm['localPort'])])
assert f"tcp:{vm['localPort']} " not in run(['forward','--list'])
run(['shell','am','force-stop',pkg])
assert run(['uninstall',pkg])=='Success'
assert not run(['shell','pm','list','packages',pkg])
remaining=run(['shell','pm','list','packages','com.pipocket.pipoc']).splitlines()
assert 'package:com.pipocket.pipoc' in remaining and 'package:com.pipocket.pipoc.debug' in remaining
pid=fix['serverPid']
p=subprocess.run(['powershell','-NoProfile','-Command',f'(Get-CimInstance Win32_Process -Filter "ProcessId={pid}").CommandLine'],capture_output=True,text=True)
assert p.returncode==0 and fix['serverScript'] in p.stdout
p=subprocess.run(['powershell','-NoProfile','-Command',f'Stop-Process -Id {pid} -ErrorAction Stop; if (Get-Process -Id {pid} -ErrorAction SilentlyContinue) {{ exit 1 }}'],capture_output=True,text=True)
assert p.returncode==0,p.stderr
run(['shell','am','start','-n','io.github.ccch1mneyyy.dsh_app/io.github.ccch1mneyyy.dsh_app.LauncherMist'])
record={'packageRemovedAndAbsent':True,'ownRemoteTransferRootRemovedAndAbsent':True,'ownReverseRemovedAndAbsent':True,'ownVmForwardRemovedAndAbsent':True,'serverStopped':True,'originalFormalAndDebugStillInstalled':remaining,'imeChanged':False,'systemAccessibilitySettingsChanged':False,'businessUiTaps':0,'modelSends':0,'engineStarted':False,'scope':'Exact newly installed owned package, nonce transfer tree and owned two port mappings only; old packages/configurations and other device/host leases untouched'}
(out/'CLEANUP.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record))
