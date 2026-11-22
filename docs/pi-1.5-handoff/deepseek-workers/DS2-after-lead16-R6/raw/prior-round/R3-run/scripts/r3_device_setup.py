import hashlib, json, re, shlex, subprocess, time
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
SERIAL='emulator-5606'; PKG='com.pipocket.pipoc.lead.debug'
APK=str(WS/'work'/'candidate-r3-debug.apk')
BASE=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/files/ds6/fixture')
res={'steps':[]}
def adb(args,timeout=300,text=True):
    try:
        p=subprocess.run(['adb','-s',SERIAL,*args],capture_output=True,text=text,timeout=timeout)
        return {'exit':p.returncode,'stdout':p.stdout if text else (p.stdout or b'').decode('utf-8','replace'),'stderr':p.stderr if text else (p.stderr or b'').decode('utf-8','replace')}
    except subprocess.TimeoutExpired:
        return {'exit':'TIMEOUT','stdout':'','stderr':''}
def sh(c,t=180): return adb(['shell',c],timeout=t)
def run_as(c,t=180): return sh('run-as '+PKG+' sh -c '+shlex.quote(c),t=t)
def rec(n,r,lim=4000): res['steps'].append({'name':n,'exit':r.get('exit'),'stdout':(r.get('stdout') or '')[-lim:],'stderr':(r.get('stderr') or '')[-500:]})
def write_chunked(remote,data,chunk=3000):
    for i in range(0,len(data),chunk):
        part=data[i:i+chunk]; op='>' if i==0 else '>>'
        subprocess.run(['adb','-s',SERIAL,'shell','run-as '+PKG+' sh -c '+shlex.quote('cat '+op+' '+remote)],input=part,capture_output=True,timeout=240)
# boot wait
for i in range(120):
    p=sh('getprop sys.boot_completed',t=30)
    if (p.get('stdout') or '').strip()=='1': break
    time.sleep(5)
rec('booted', {'exit':0,'stdout':(sh('getprop sys.boot_completed',t=30).get('stdout') or '').strip()})
sh('input keyevent KEYCODE_WAKEUP'); sh('wm dismiss-keyguard')
for pkg in ['com.google.android.googlequicksearchbox','com.google.android.apps.photos','com.google.android.apps.messaging','com.google.android.dialer','com.google.android.healthconnect.controller','com.google.android.adservices.api','com.google.android.apps.safetyhub','com.google.android.projection.gearhead','com.google.android.accessibility.switchaccess']:
    sh('pm disable-user --user 0 '+pkg,t=60)
for k in ['window_animation_scale','transition_animation_scale','animator_duration_scale']: sh('settings put global '+k+' 0')
rec('install', adb(['install','-r','-g',APK],timeout=900), 600)
rec('pkgs', sh('pm list packages | grep pipocket'))
sh('am start -n '+PKG+'/com.pipocket.pipocket.MainActivity'); time.sleep(12)
# UI helper
def dump(name):
    sh('uiautomator dump /sdcard/ds2r3/'+name+'.xml',t=150); adb(['pull','/sdcard/ds2r3/'+name+'.xml',str(EV/(name+'.xml'))],timeout=90)
def nodes(name,needle=None,clk=False,cls=None):
    p=EV/(name+'.xml')
    if not p.exists(): return []
    txt=p.read_text(encoding='utf-8',errors='replace'); out=[]
    for m in re.finditer(r'<node[^>]*>',txt):
        n=m.group(0)
        cd=(re.search(r'content-desc="([^"]*)"',n).group(1) if 'content-desc="' in n else '')
        tx=(re.search(r'text="([^"]*)"',n).group(1) if 'text="' in n else '')
        cl=(re.search(r'class="([^"]*)"',n).group(1) if 'class="' in n else '')
        hint=(re.search(r'hint="([^"]*)"',n).group(1) if 'hint="' in n else '')
        isc='clickable="true"' in n
        if clk and not isc: continue
        if cls and cls not in cl: continue
        if needle and needle not in (cd+' '+tx+' '+hint): continue
        b=re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',n)
        out.append({'cd':cd,'text':tx,'cls':cl,'hint':hint,'clickable':isc,'bounds':[int(x) for x in b.groups()] if b else None})
    return out
def tap(n):
    b=n['bounds']; sh('input tap %d %d'%((b[0]+b[2])//2,(b[1]+b[3])//2))
sh('mkdir -p /sdcard/ds2r3')
# install engine assets
dump('a0'); et=[n for n in nodes('a0','引擎',clk=True) if n['cd']=='引擎']
if et: tap(et[0]); time.sleep(3); dump('a1')
inst=[n for n in nodes('a1','安装引擎资产',clk=True)]
res['installBtn']=len(inst)
if inst:
    tap(inst[0])
    for i in range(120):
        time.sleep(5)
        if (run_as('cat files/.engine-assets-active.json 2>/dev/null || echo NO').get('stdout') or '').strip()!='NO': break
rec('marker', run_as('cat files/.engine-assets-active.json 2>/dev/null || echo NOMARKER'), 400)
# configs + fixtures into home (engine cwd)
run_as('mkdir -p files/pihome/extensions')
write_chunked('files/pihome/settings.json', json.dumps({'defaultThinkingLevel':'off','packages':['npm:pi-lens@4.4.8']}).encode())
write_chunked('files/engine_args.json', json.dumps({'diagCompactFrames':True,'env':{'PI_LENS_DEBUG':'1'}}).encode())
write_chunked('files/pihome/extensions/ds2r1-matrix-faux.ts', (BASE/'matrix-faux.ts').read_bytes())
for name,data in {'run-id.txt':('ds2r3-'+time.strftime('%Y%m%d-%H%M%S')+chr(10)).encode(),
                  'run-nonce.txt':(hashlib.sha256(str(time.time()).encode()).hexdigest()+chr(10)).encode(),
                  'series-id.txt':('ds2r3-series'+chr(10)).encode(),
                  'sample.ts':(BASE/'sample.ts').read_bytes(),
                  'sample.initial.ts':(BASE/'sample.initial.ts').read_bytes(),
                  'package.json':(BASE/'package.json').read_bytes(),
                  'tsconfig.json':(BASE/'tsconfig.json').read_bytes()}.items():
    write_chunked('files/'+name, data)
rec('verify-writes', run_as('sha256sum files/run-id.txt files/sample.ts files/pihome/extensions/ds2r1-matrix-faux.ts'), 600)
rec('settings', run_as('cat files/pihome/settings.json'),300)
rec('eargs', run_as('cat files/engine_args.json'),300)
(EV/'setup-r3.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({s['name']:s['exit'] for s in res['steps']},indent=1))
print('installBtn', res.get('installBtn'))
print('marker', (res['steps'][-5].get('stdout') or '')[:200] if len(res['steps'])>5 else '')
print('writes', (res['steps'][-3].get('stdout') or '')[:500])