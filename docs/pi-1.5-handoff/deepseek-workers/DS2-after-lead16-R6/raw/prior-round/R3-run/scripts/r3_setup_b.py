import hashlib, json, shlex, subprocess, time
from pathlib import Path
WS=Path(r'D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'); EV=WS/'evidence'
SERIAL='emulator-5606'; PKG='com.pipocket.pipoc.lead.debug'
BASE=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS2/files/ds6/fixture')
res={'files':[]}
def sh(c,t=180): return subprocess.run(['adb','-s',SERIAL,'shell',c],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=t)
def run_as(c,t=180): return sh('run-as '+PKG+' sh -c '+shlex.quote(c),t=t)
def write_chunked(remote,data,chunk=3000):
    for i in range(0,len(data),chunk):
        part=data[i:i+chunk]; op='>' if i==0 else '>>'
        subprocess.run(['adb','-s',SERIAL,'shell','run-as '+PKG+' sh -c '+shlex.quote('cat '+op+' '+remote)],input=part,capture_output=True,timeout=240)
run_as('mkdir -p files/pihome/extensions')
sample=('// ds2r2 project fixture' + chr(10) + 'export function alpha(a: number): number {' + chr(10) + '  const unused = a * 2;' + chr(10) + '  return a + 1;' + chr(10) + '}' + chr(10) + 'export const beta = alpha(41);' + chr(10) + 'export const gamma: number = "not-a-number";' + chr(10)).encode()
run_id='ds2r3-'+time.strftime('%Y%m%d-%H%M%S'); nonce=hashlib.sha256((run_id+'s').encode()).hexdigest()
items={'files/pihome/settings.json':json.dumps({'defaultThinkingLevel':'off','packages':['npm:pi-lens@4.4.8']}).encode(),
       'files/engine_args.json':json.dumps({'diagCompactFrames':True,'env':{'PI_LENS_DEBUG':'1'}}).encode(),
       'files/pihome/extensions/ds2r1-matrix-faux.ts':(BASE/'matrix-faux.ts').read_bytes(),
       'files/run-id.txt':(run_id+chr(10)).encode(),'files/run-nonce.txt':(nonce+chr(10)).encode(),'files/series-id.txt':('ds2r3-series'+chr(10)).encode(),
       'files/sample.ts':sample,'files/sample.initial.ts':sample,
       'files/package.json':('{"name":"ds2r3-project","private":true,"version":"0.0.0"}' + chr(10)).encode(),'files/tsconfig.json':('{"compilerOptions":{"strict":true,"target":"ES2020","module":"ESNext"},"include":["sample.ts"]}' + chr(10)).encode()}
def sha(b): return hashlib.sha256(b).hexdigest()
for remote,data in items.items():
    write_chunked(remote,data)
    back=run_as('sha256sum '+remote)
    got=(back.stdout or '').split()[0] if (back.stdout or '').strip() else None
    res['files'].append({'dst':remote,'bytes':len(data),'match':got==sha(data)})
res['runId']=run_id; res['nonceSha256']=sha(nonce.encode())
res['settings']=(run_as('cat files/pihome/settings.json').stdout or '')[:200]
res['eargs']=(run_as('cat files/engine_args.json').stdout or '')[:200]
res['marker']=(run_as('cat files/.engine-assets-active.json 2>/dev/null || echo NO').stdout or '')[:300]
res['lsLensTool']=run_as('ls -la files/tools 2>&1 | head -8; echo ---; ls -la files/pipocket-lens-bin 2>&1 | head -5').stdout[:600]
(EV/'setup-r3b.json').write_text(json.dumps(res,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({k:res[k] for k in ('files','runId','marker')},ensure_ascii=False)[:1500])
print('LENS TOOL DIR:', res['lsLensTool'])