from pathlib import Path
import json, os, subprocess, sys, time

OUT=Path(__file__).resolve().parent/'tablet'/'install-watch'
OUT.mkdir(parents=True,exist_ok=True)
ADB=['D:/Android/sdk/platform-tools/adb.exe','-s','02888C1205441540']
APK=Path(__file__).resolve().parent.parent/'C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk'
if '--worker' not in sys.argv:
    assert not (OUT/'status.json').exists()
    flags=subprocess.CREATE_NO_WINDOW
    with (OUT/'worker.stdout').open('wb') as stdout,(OUT/'worker.stderr').open('wb') as stderr:
        process=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--worker'],stdout=stdout,stderr=stderr,creationflags=flags)
    print('WATCHER',process.pid)
else:
    start=time.time()
    focus=subprocess.check_output([*ADB,'shell','dumpsys','window']).decode('utf-8','replace')
    assert any('mCurrentFocus=' in line and 'com.pipocket.pipoc/' in line for line in focus.splitlines())
    with (OUT/'install.stdout').open('wb') as stdout,(OUT/'install.stderr').open('wb') as stderr:
        args=[*ADB,'install','--no-streaming',str(APK)]
        process=subprocess.Popen(args,stdout=stdout,stderr=stderr,creationflags=subprocess.CREATE_NO_WINDOW)
        observed=[]
        captured=False
        while process.poll() is None and time.time()-start<180:
            data=subprocess.check_output([*ADB,'shell','dumpsys','window']).decode('utf-8','replace')
            current=next((line.strip() for line in data.splitlines() if 'mCurrentFocus=' in line),'')
            observed.append({'at':time.time(),'focus':current})
            if not captured and any(name in current for name in ['securitycenter','packageinstaller','permissioncontroller']):
                image=subprocess.check_output([*ADB,'exec-out','screencap','-p'])
                (OUT/'system-install.png').write_bytes(image)
                (OUT/'system-focus.txt').write_text(current,encoding='utf-8')
                captured=True
            (OUT/'status.json').write_text(json.dumps({'at':time.time(),'pending':True,'screenCaptured':captured,'focus':current}),encoding='utf-8')
            time.sleep(0.25)
        if process.poll() is None:
            process.terminate()
            process.wait(timeout=10)
        (OUT/'focus-observations.json').write_text(json.dumps(observed,indent=2),encoding='utf-8')
        (OUT/'status.json').write_text(json.dumps({'argv':args,'cwd':str(Path.cwd()),'started':start,'finished':time.time(),
            'pending':False,'exit':process.returncode,'screenCaptured':captured,'systemInputPerformed':False},indent=2),encoding='utf-8')
