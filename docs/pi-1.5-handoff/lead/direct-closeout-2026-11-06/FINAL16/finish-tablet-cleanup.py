from pathlib import Path
import json
import socket
import subprocess

out=Path(__file__).resolve().parent/'tablet'
fix=json.loads((out/'FIXTURE.json').read_text())
vm=json.loads((out/'VM-FORWARD.json').read_text())
adb='D:/Android/sdk/platform-tools/adb.exe'
records=[]
def run(tail,allowed=(0,)):
    argv=[adb,'-s',fix['serial'],*tail]
    p=subprocess.run(argv,capture_output=True,timeout=30)
    records.append({'argv':argv,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
    assert p.returncode in allowed,p.stderr
    return p.stdout.decode().strip()
assert not run(['shell','pm','list','packages',fix['package']])
assert not run(['shell','ls',fix['transferOwner']['remoteRoot']],allowed=(1,2))
assert 'tcp:18886' not in run(['reverse','--list'])
assert 'tcp:'+str(vm['localPort'])+' ' not in run(['forward','--list'])
remaining=run(['shell','pm','list','packages','com.pipocket.pipoc']).splitlines()
assert 'package:com.pipocket.pipoc' in remaining and 'package:com.pipocket.pipoc.debug' in remaining
pid=fix['serverPid']
check=subprocess.run(['powershell','-NoProfile','-Command',f'$item = Get-CimInstance Win32_Process -Filter "ProcessId={pid}"; if ($null -ne $item) {{ exit 1 }}; exit 0'],capture_output=True,text=True)
assert check.returncode==0,check.stderr
with socket.socket() as s: s.bind(('127.0.0.1',18886))
run(['shell','am','start','-n','io.github.ccch1mneyyy.dsh_app/io.github.ccch1mneyyy.dsh_app.LauncherMist'])
(out/'CLEANUP-FINAL-READS.json').write_text(json.dumps(records,indent=2),encoding='utf8')
record={'packageRemovedAndAbsent':True,'ownRemoteTransferRootRemovedAndAbsent':True,'ownReverseRemovedAndAbsent':True,'ownVmForwardRemovedAndAbsent':True,'serverStoppedAndPortFree':True,'originalFormalAndDebugStillInstalled':remaining,'imeChangedByThisTask':False,'systemAccessibilitySettingsChangedByThisTask':False,'businessUiTaps':0,'modelSends':0,'engineStarted':False,'stopCheckCorrection':'Original Stop-Process followed by silent Get-Process absence check returned exit1. No repeated stop/delete; independent CIM absence read and port bind verified actual server exit.','scope':'Only exact newly installed owned package/nonce tree/owned port mappings were removed; prior denied host roots untouched'}
(out/'CLEANUP.json').write_text(json.dumps(record,indent=2),encoding='utf8')
print(json.dumps(record))
