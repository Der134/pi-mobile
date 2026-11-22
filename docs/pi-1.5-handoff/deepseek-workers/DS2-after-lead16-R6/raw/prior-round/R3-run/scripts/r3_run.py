import json, re, shlex, subprocess, time
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
SERIAL='emulator-5606'; PKG='com.pipocket.pipoc.lead.debug'
res={'steps':[]}
def adb(args,timeout=300,text=True):
    try:
        p=subprocess.run(['adb','-s',SERIAL,*args],capture_output=True,text=text,timeout=timeout)
        return {'exit':p.returncode,'stdout':p.stdout if text else (p.stdout or b'').decode('utf-8','replace'),'stderr':''}
    except subprocess.TimeoutExpired: return {'exit':'TIMEOUT','stdout':'','stderr':''}
def sh(c,t=180): return adb(['shell',c],timeout=t)
def run_as(c,t=180): return sh('run-as '+PKG+' sh -c '+shlex.quote(c),t=t)
def dump(name):
    sh('uiautomator dump /sdcard/ds2r3/'+name+'.xml',t=150); adb(['pull','/sdcard/ds2r3/'+name+'.xml',str(EV/(name+'.xml'))],timeout=90)
def nodes(name,needle=None,clk=False):
    p=EV/(name+'.xml')
    if not p.exists(): return []
    txt=p.read_text(encoding='utf-8',errors='replace'); out=[]
    for m in re.finditer(r'<node[^>]*>',txt):
        n=m.group(0)
        cd=(re.search(r'content-desc="([^"]*)"',n).group(1) if 'content-desc="' in n else '')
        tx=(re.search(r'text="([^"]*)"',n).group(1) if 'text="' in n else '')
        isc='clickable="true"' in n
        if clk and not isc: continue
        if needle and needle not in (cd+' '+tx): continue
        b=re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',n)
        out.append({'cd':cd,'text':tx,'bounds':[int(x) for x in b.groups()] if b else None})
    return out
def tap(n):
    b=n['bounds']; sh('input tap %d %d'%((b[0]+b[2])//2,(b[1]+b[3])//2))
sh('mkdir -p /sdcard/ds2r3'); sh('input keyevent KEYCODE_WAKEUP'); sh('wm dismiss-keyguard'); time.sleep(2)
sh('am start -n '+PKG+'/com.pipocket.pipocket.MainActivity'); time.sleep(10)
dump('b0'); et=[n for n in nodes('b0','引擎',clk=True) if n['cd']=='引擎']
if et: tap(et[0]); time.sleep(3); dump('b1')
inst=[n for n in nodes('b1','安装引擎资产',clk=True)]
if inst:
    tap(inst[0])
    for i in range(120):
        time.sleep(5)
        if (run_as('cat files/.engine-assets-active.json 2>/dev/null || echo NO').get('stdout') or '').strip()!='NO': break
res['marker']=(run_as('cat files/.engine-assets-active.json 2>/dev/null || echo NO').get('stdout') or '').strip()[:200]
# start engine
dump('b2'); st=[n for n in nodes('b2','启动引擎',clk=True)]
res['startBtn']=len(st)
if not st:
    f=[n for n in nodes('b2','强制复位',clk=True)] or [n for n in nodes('b2','强制重启',clk=True)]
    if f: tap(f[0]); time.sleep(6); dump('b3'); st=[n for n in nodes('b3','启动引擎',clk=True)]; res['startBtnAfterForce']=len(st)
if st: tap(st[0])
base=(run_as('cat files/logs/engine-2026-11-06.log 2>/dev/null || echo NOLOG').get('stdout') or '')
for i in range(90):
    time.sleep(5)
    lg=(run_as('cat files/logs/engine-2026-11-06.log 2>/dev/null || echo NOLOG').get('stdout') or '')
    if lg.count('引擎启动')>base.count('引擎启动'): break
res['engineLog']=(run_as('cat files/logs/engine-2026-11-06.log 2>/dev/null || echo NOLOG').get('stdout') or '')[-1500:]
res['toolsDir']=(run_as('ls -la files/tools 2>&1 | head -8').get('stdout') or '')[:500]
# new session
dump('b4'); stabs=[n for n in nodes('b4','会话',clk=True) if n['cd']=='会话']
if stabs: tap(stabs[0]); time.sleep(2); dump('b5')
news=[n for n in nodes('b5','新建会话',clk=True)]
if news: tap(news[0]); time.sleep(4)
# poll events
start=time.time(); last={}
while time.time()-start<420:
    time.sleep(10)
    ev=adb(['exec-out','run-as',PKG,'cat','files/device-events.jsonl'],timeout=60,text=False)
    cur=ev.get('stdout') or ''
    last={'bytes':len(cur),'tools':cur.count('"type":"tool_result"'),'ast':cur.count('ast_grep'),'final':'"fixture_final"' in cur}
    if last['final'] or (last['ast']>=3 and last['tools']>=8): break
res['poll']=last
evp=adb(['exec-out','run-as',PKG,'cat','files/device-events.jsonl'],timeout=90,text=False)
(EV/'r3-events.jsonl').write_text(evp.get('stdout') or '',encoding='utf-8')
res['piLens']=(run_as('tail -30 files/.pi-lens/extension.log 2>/dev/null').get('stdout') or '')[-2500:]
(EV/'r3-run.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:res.get(k) for k in ('marker','startBtn','poll')},ensure_ascii=False)[:1200])
print('TOOLSDIR:', res.get('toolsDir'))
print('LOG:', (res.get('engineLog') or '')[-800:])