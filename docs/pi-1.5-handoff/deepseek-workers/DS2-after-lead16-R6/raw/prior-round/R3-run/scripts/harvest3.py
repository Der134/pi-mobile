import json,shlex,subprocess
S='emulator-5606'; P='com.pipocket.pipoc.lead.debug'
def run(a,text=True,t=120): return subprocess.run(['adb','-s',S,*a],capture_output=True,text=text,timeout=t)
def ra(c): return run(['shell','run-as '+P+' sh -c '+shlex.quote(c)]).stdout or ''
ev=run(['exec-out','run-as',P,'cat','files/device-events.jsonl'],text=False).stdout or b''
txt=ev.decode('utf-8','replace')
open(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd\evidence\r3-events3.jsonl','w',encoding='utf-8').write(txt)
rows=[]
for line in txt.splitlines():
    try: o=json.loads(line)
    except: continue
    d=o.get('data') or {}
    rows.append((o.get('type'), d.get('toolName'), d.get('isError'), (d.get('contentText') or '')[:160].replace(chr(10),' ')))
print('events bytes',len(ev),'rows',len(rows))
for r in rows: print(r)
print('TOOLS DIR:', (ra('ls -la files/tools 2>&1 | head -6'))[:300])
print('LOG:', (ra('tail -c 500 files/logs/engine-2026-11-06.log'))[-500:])