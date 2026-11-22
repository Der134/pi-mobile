from pathlib import Path
import json, subprocess, tempfile, time

OUT = Path(__file__).resolve().parent
LOG = OUT/'tablet'
ADB = ['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
baseline = json.loads((LOG/'BASELINE.json').read_text(encoding='utf-8'))
def call(name, args):
    result = subprocess.run([*ADB,*args],capture_output=True,timeout=45,check=True)
    (LOG/(name+'.stdout')).write_bytes(result.stdout)
    (LOG/(name+'.stderr')).write_bytes(result.stderr)
    with (LOG/'commands.jsonl').open('a',encoding='utf-8') as file:
        file.write(json.dumps({'name':name,'time':time.time(),'argv':[*ADB,*args],'exit':result.returncode,'cwd':str(Path.cwd())})+'\n')
    return result.stdout.decode('utf-8',errors='replace')
packages = call('packages-after',['shell','pm','list','packages','com.pipocket'])
assert 'package:com.pipocket.pipoc.debug\n' not in packages
base_path = call('formal-path-after',['shell','pm','path',baseline['formalPackage']]).strip().removeprefix('package:')
assert base_path == baseline['formalBasePath']
base_sha = call('formal-sha-after',['shell','sha256sum',base_path]).split()[0]
assert base_sha == baseline['formalBaseSha256']
ime = call('ime-after',['shell','settings','get','secure','default_input_method']).strip()
assert ime == baseline['inputMethod']
focus = call('focus-after',['shell','dumpsys','window'])
assert any('mCurrentFocus=' in line and baseline['formalPackage']+'/' in line for line in focus.splitlines())
call('remove-owned-dump',['shell','rm','-f','/sdcard/probe-c4-ui.xml'])
owned = Path(json.loads((OUT/'DEVICE-TEMP.json').read_text(encoding='utf-8'))['path']).resolve()
assert owned.parent == Path(tempfile.gettempdir()).resolve()
assert owned.name.startswith('pipocket-C4-R1-device-')
assert not list(owned.iterdir())
owned.rmdir()
result = {'classification':'FACT','debugInstallation':'refused: INSTALL_FAILED_USER_RESTRICTED: Install canceled by user',
    'retried':False,'debugAbsent':True,'formalBaseSha256':base_sha,'formalUnchanged':True,
    'inputMethod':ime,'inputMethodRestored':True,'foreground':baseline['formalPackage'],
    'deviceConfigurationWrites':0,'hostOwnedTemp':str(owned),'hostOwnedTempEmptyBeforeDelete':True,
    'hostOwnedTempDeleted':not owned.exists(),'screenEvidence':'20-restored.png;20-restored-screen.json',
    'deviceCandidateFunctionalTests':'UNKNOWN: isolated debug install was refused; no alternate installer retry'}
(LOG/'CLOSEOUT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
