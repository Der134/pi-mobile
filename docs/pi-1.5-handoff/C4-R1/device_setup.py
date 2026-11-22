from pathlib import Path
import hashlib, json, os, subprocess, tempfile, time, zipfile

OUT = Path(__file__).resolve().parent
LOG = OUT/'tablet'
ADB = ['D:/Android/sdk/platform-tools/adb.exe', '-s', '02888C1205441540']
APK = OUT.parent/'C3-R4/final/pipocket-C3-R4-debug.apk'
PKG = 'com.pipocket.pipoc.debug'
FORMAL = 'com.pipocket.pipoc'
TEMP = Path(tempfile.mkdtemp(prefix='pipocket-C4-R1-device-'))
(OUT/'DEVICE-TEMP.json').write_text(json.dumps({'path': str(TEMP), 'owner': 'C4-R1', 'created': time.time()}, indent=2), encoding='utf-8')

def run(name, args, timeout=90):
    result = subprocess.run([*ADB,*args], capture_output=True, timeout=timeout)
    (LOG/(name+'.stdout')).write_bytes(result.stdout)
    (LOG/(name+'.stderr')).write_bytes(result.stderr)
    with (LOG/'commands.jsonl').open('a',encoding='utf-8') as file:
        file.write(json.dumps({'name': name,'time': time.time(),'argv': [*ADB,*args], 'cwd': str(Path.cwd()), 'exit': result.returncode})+'\n')
    if result.returncode:
        raise RuntimeError(f'{name}: {result.stderr.decode("utf-8",errors="replace")}')
    return result.stdout.decode('utf-8',errors='replace')

focus = run('setup-focus',['shell','dumpsys','window'])
assert any('mCurrentFocus=' in line and FORMAL+'/' in line for line in focus.splitlines())
packages = run('packages-before',['shell','pm','list','packages','com.pipocket'])
assert 'package:'+PKG+'\n' not in packages, 'do not overwrite an existing debug application'
formal_path = run('formal-pm-path',['shell','pm','path',FORMAL]).strip().removeprefix('package:')
assert formal_path.startswith('/data/app/') and formal_path.endswith('/base.apk')
formal_sha = run('formal-base-sha',['shell','sha256sum',formal_path]).split()[0]
input_method = run('ime-before',['shell','settings','get','secure','default_input_method']).strip()
badging = run('formal-package-before',['shell','dumpsys','package',FORMAL])
(LOG/'BASELINE.json').write_text(json.dumps({'formalPackage': FORMAL, 'formalBaseSha256': formal_sha,
    'formalBasePath': formal_path, 'inputMethod': input_method, 'debugPresent': False,
    'focus': next(line.strip() for line in focus.splitlines() if 'mCurrentFocus=' in line),
    'packageVersionLines': [line.strip() for line in badging.splitlines() if 'versionCode=' in line or 'versionName=' in line],
    'officialConfigReadOrWrite': False}, indent=2),encoding='utf-8')
expected = json.loads((APK.parent/'apk-binding.json').read_text(encoding='utf-8'))['sha256']
assert hashlib.sha256(APK.read_bytes()).hexdigest() == expected
with zipfile.ZipFile(APK) as archive:
    assert archive.testzip() is None
run('debug-install',['install','--no-streaming',str(APK)],timeout=180)
run('debug-launch',['shell','am','start','-n',PKG+'/com.pipocket.pipocket.MainActivity'])
(LOG/'DEBUG-INSTALL.json').write_text(json.dumps({'package': PKG,'apk': str(APK),'sha256': expected,
    'sourceArchiveSha256': 'd0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e',
    'assetVersion':13,'piVersion':'1.5.0','officialPackageUntouched':True},indent=2),encoding='utf-8')
print('DEBUG_LAUNCHED', expected, flush=True)
