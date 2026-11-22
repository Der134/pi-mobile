import json,re,shlex,subprocess,time
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
S='emulator-5606'; P='com.pipocket.pipoc.lead.debug'
def sh(c,t=180): return subprocess.run(['adb','-s',S,'shell',c],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=t)
def ra(c,t=180): return sh('run-as '+P+' sh -c '+shlex.quote(c),t=t)
def adb(a,t=180): return subprocess.run(['adb','-s',S,*a],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=t)
def dump(n):
    sh('uiautomator dump /sdcard/ds2r3/'+n+'.xml',t=150); adb(['pull','/sdcard/ds2r3/'+n+'.xml',str(EV/(n+'.xml'))])
def nd(n):
    p=EV/(n+'.xml')
    if not p.exists(): return []
    t=p.read_text(encoding='utf-8',errors='replace'); o=[]
    for m in re.finditer(r'<node[^>]*>',t):
        x=m.group(0); cd=(re.search(r'content-desc="([^"]*)"',x).group(1) if 'content-desc="' in x else ''); tx=(re.search(r'text="([^"]*)"',x).group(1) if 'text="' in x else '')
        b=re.search(r'bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"',x)
        if (cd or tx) and 'clickable="true"' in x: o.append((cd or tx,[int(v) for v in b.groups()]))
    return o
def tap(b): sh('input tap %d %d'%((b[0]+b[2])//2,(b[1]+b[3])//2))
sh('input keyevent KEYCODE_WAKEUP'); sh('wm dismiss-keyguard'); sh('am start -n '+P+'/com.pipocket.pipocket.MainActivity',t=60); time.sleep(10)
dump('c1'); L=nd('c1')
eng=[b for t,b in L if t=='引擎']
if eng: tap(eng[0]); time.sleep(3); dump('c2'); L2=nd('c2')
st=[b for t,b in nd('c2') if '启动引擎' in t] if eng else []
for _ in range(3):
    if st: break
    dump('c3'); st=[b for t,b in nd('c3') if '启动引擎' in t]
    if not st: time.sleep(6)
out={'labels':[t for t,b in L][:12],'start':len(st)}
if st:
    tap(st[0])
    for i in range(60):
        time.sleep(5)
        lg=(ra('cat files/logs/engine-2026-11-06.log 2>/dev/null || echo NOLOG').stdout or '')
        if '引擎启动' in lg: break
    out['log']=lg[-400:]
    time.sleep(15)
    out['tools']=(ra('ls -la files/tools 2>&1 | head -6').stdout or '')[:400]
    st2=[b for t,b in nd('c3') if False]
    dump('c4'); tabs=[b for t,b in nd('c4') if t=='会话']
    if tabs: tap(tabs[0]); time.sleep(3); dump('c5')
    new=[b for t,b in nd('c5') if '新建会话' in t]
    if new: tap(new[0]); time.sleep(5)
    st=time.time(); last={}
    while time.time()-st<360:
        time.sleep(10)
        ev=adb(['exec-out','run-as',P,'cat','files/device-events.jsonl'],text=False,timeout=60).stdout or ''
        last={'b':len(ev),'tools':ev.count('"type":"tool_result"'),'ast':ev.count('ast_grep'),'fin':'"fixture_final"' in ev}
        if last['fin'] or last['ast']>=3: break
    out['poll']=last
    evv=adb(['exec-out','run-as',P,'cat','files/device-events.jsonl'],text=False,timeout=90).stdout or ''
    (EV/'r3-events2.jsonl').write_text(evv,encoding='utf-8')
(EV/'r3-run2.json').write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False)[:1800])