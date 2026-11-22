
import json, hashlib, re, subprocess, zipfile, shutil
from pathlib import Path
ROOT = Path(r'D:/PiAndroidTemp/workspaces/DS1-after-lead16-R1-20261106-045537')
ZIP = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip')
DISP = Path('D:/PiAndroidDispatch/pi-1.5-final-20261106')
V1 = Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-2026-11-06')
def sha(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for c in iter(lambda: f.read(1<<20), b''): h.update(c)
    return h.hexdigest()

targets = {
 'fresh': dict(member='app/test/host/ds1_r2_exception_host.dart',
   frozen='2f215dc9a502fc7f874a49caaf7c37f45b95154bbc9386e14b8a81477602bdf5',
   v2=DISP/'tests-host-fresh-budget.patch', v1=V1/'tests-rfc-first-save-budget-narrow.patch',
   claimed='25d3154522dd30faab045dd6a8c6df0ca1bf897469b8bd34b5f4b47772b82883'),
 'firstsave': dict(member='app/test/host/leader_settings_closeout_test.dart',
   frozen='62fec0d663079ccc9f297df04862f0b8516aabf039d8767e93f1ef177f562bfe',
   v2=DISP/'tests-host-first-save-budget.patch', v1=V1/'tests-rfc-closeout-first-save-budget-fixed.patch',
   claimed='95f03c294e40c130eab1657ac629531d9c9c7f0bce307477ede90e036f93fec2'),
}
def parse_patch(p):
    raw = p.read_bytes()
    pl = raw.split(b'\n')
    if pl and pl[-1]==b'': pl=pl[:-1]
    hunks=[]; i=0
    while i < len(pl):
        m = re.match(rb'^@@ -(\d+),(\d+) \+(\d+),(\d+) @@', pl[i])
        if m:
            os_,oc,ns,nc = map(int, m.groups()); i+=1
            old=[]; new=[]
            while i < len(pl) and not pl[i].startswith(b'@@') and not pl[i].startswith(b'--- '):
                ln = pl[i]
                if ln.startswith(b'\\'): i+=1; continue
                if ln == b'': i+=1; continue
                tag, body = ln[:1], ln[1:]
                if tag == b' ': old.append(body); new.append(body)
                elif tag == b'-': old.append(body)
                elif tag == b'+': new.append(body)
                i+=1
            hunks.append(dict(oldStart=os_, oldCount=oc, newStart=ns, newCount=nc, old=old, new=new))
            continue
        i+=1
    return raw, hunks

def apply_strict(lines, hunks):
    out=[]; pos=0; log=[]
    for h in hunks:
        start=h['oldStart']-1
        if start<pos: raise SystemExit('overlap')
        ctx=lines[start:start+h['oldCount']]
        if ctx != h['old']:
            raise SystemExit('mismatch oldStart=%d\nE=%r\nA=%r' % (h['oldStart'], h['old'][:3], ctx[:3]))
        out.extend(lines[pos:start]); out.extend(h['new']); pos=start+h['oldCount']
        log.append(dict(oldStart=h['oldStart'], oldCount=h['oldCount'], newCount=h['newCount'], exact=True))
    out.extend(lines[pos:])
    return out, log

def code_only(lines):
    res=[]
    for ln in lines:
        s=ln.strip()
        if not s: continue
        if s.startswith(b'//'): continue
        res.append(ln.rstrip())
    return b'\n'.join(res)+b'\n'

report={'zip':str(ZIP),'patches':{},'gitApply':{}}
zf=zipfile.ZipFile(ZIP)
frozen_dir=ROOT/'frozen'; frozen_dir.mkdir(parents=True, exist_ok=True)
for key,t in targets.items():
    data = zf.read(t['member'])
    entry=dict(member=t['member'], frozenBytes=len(data), frozenSha256=sha(data),
               frozenShaMatchesClaim=sha(data)==t['frozen'],
               crlf=data.count(b'\r\n'), bareLF=data.count(b'\n')-data.count(b'\r\n'),
               endsWithNewline=data.endswith(b'\n'))
    fp=frozen_dir/t['member']; fp.parent.mkdir(parents=True, exist_ok=True); fp.write_bytes(data)
    lines=data.split(b'\n')
    if lines and lines[-1]==b'': lines=lines[:-1]
    for tag in ('v2','v1'):
        praw, hunks = parse_patch(t[tag])
        rev, log = apply_strict(lines, hunks)
        rb=b'\n'.join(rev)+b'\n'
        entry[tag]=dict(patch=str(t[tag]).replace('\\','/'), patchSha256=sha(praw),
                        patchCrlf=praw.count(b'\r\n'), patchBareLF=praw.count(b'\n')-praw.count(b'\r\n'),
                        hunks=len(hunks), applyLog=log, revisedBytes=len(rb), revisedSha256=sha(rb),
                        codeOnlySha256=sha(code_only(rev)))
        (frozen_dir/('revised-%s-%s' % (tag, Path(t['member']).name))).write_bytes(rb)
    entry['codeOnlyEqualV1V2'] = entry['v1']['codeOnlySha256']==entry['v2']['codeOnlySha256']
    v1r=(frozen_dir/('revised-v1-%s'%Path(t['member']).name)).read_bytes().split(b'\n')
    v2r=(frozen_dir/('revised-v2-%s'%Path(t['member']).name)).read_bytes().split(b'\n')
    import difflib
    delta=[d for d in difflib.unified_diff([x.decode('utf-8','replace') for x in v1r],[x.decode('utf-8','replace') for x in v2r],'v1','v2',lineterm='',n=0)
           if d[:1] in ('+','-') and not d.startswith(('+++','---'))]
    entry['v1ToV2Delta']=delta
    entry['v1ToV2DeltaOnlyComments']=all(d[1:].strip().startswith('//') or d[1:].strip()=='' for d in delta)
    entry['v2ScopeLines']=[l.decode('utf-8','replace').rstrip('\r') for l in v2r if b"== 'fresh'" in l or b'final budget' in l or b'timeout: budget' in l]
    norm={}
    norm['stripCommentLines']=sha(code_only(v2r))
    norm['rawRevised']=entry['v2']['revisedSha256']
    inline=[]
    for ln in v2r:
        s=re.sub(rb'//.*$', b'', ln).rstrip()
        if s.strip(): inline.append(s)
    norm['stripInlineComments']=sha(b'\n'.join(inline)+b'\n')
    lf_join=b'\n'.join(x.replace(b'\r',b'') for x in v2r)
    norm['lfNormalizedRaw']=sha(lf_join)
    norm['lfNormalizedStripComments']=sha(code_only(lf_join.split(b'\n')))
    entry['normalizationAttempts']=norm
    entry['claimedNormalized']=t['claimed']
    entry['claimedNormalizedMatches']=[k for k,v in norm.items() if v==t['claimed']]
    report['patches'][key]=entry

repo=ROOT/'gitcheck'
if repo.exists(): shutil.rmtree(repo)
(repo/'app/test/host').mkdir(parents=True)
subprocess.run(['git','init','-q',str(repo)],check=True)
for key,t in targets.items():
    (repo/t['member']).write_bytes((frozen_dir/t['member']).read_bytes())
subprocess.run(['git','-C',str(repo),'add','-A'],check=True)
subprocess.run(['git','-C',str(repo),'-c','user.email=ds1@local','-c','user.name=ds1','commit','-qm','frozen'],check=True)
for key,t in targets.items():
    for tag in ('v2','v1'):
        r=subprocess.run(['git','-c','core.autocrlf=false','apply','--check',str(t[tag])],cwd=str(repo),capture_output=True,text=True)
        report['gitApply'][key+'/'+tag]=dict(patch=str(t[tag]).replace('\\','/'),exit=r.returncode,stderr=r.stderr.strip()[:400])
    r=subprocess.run(['git','-c','core.autocrlf=false','apply',str(t['v2'])],cwd=str(repo),capture_output=True,text=True)
    h=sha_file(repo/t['member'])
    report['gitApply'][key+'/v2-applied']=dict(exit=r.returncode,stderr=r.stderr.strip()[:200],sha256=h,
        equalsInMemory=h==report['patches'][key]['v2']['revisedSha256'])
    subprocess.run(['git','-C',str(repo),'checkout','--','.'],check=True)
(ROOT/'checks'/'PATCH-VERIFY-R1.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf-8')
for k,v in report['patches'].items():
    print('==',k,'==')
    for f in ('member','frozenBytes','frozenSha256','frozenShaMatchesClaim','crlf','bareLF'):
        print('  %-24s %s' % (f, v[f]))
    for tag in ('v2','v1'):
        print('  %s: patchSha=%s crlf=%d bareLF=%d hunks=%d revisedBytes=%d revisedSha=%s codeOnlySha=%s' % (
            tag, v[tag]['patchSha256'][:16]+'...', v[tag]['patchCrlf'], v[tag]['patchBareLF'], v[tag]['hunks'],
            v[tag]['revisedBytes'], v[tag]['revisedSha256'], v[tag]['codeOnlySha256']))
        print('      applyLog=', v[tag]['applyLog'])
    print('  codeOnlyEqualV1V2 =', v['codeOnlyEqualV1V2'])
    print('  v1ToV2DeltaOnlyComments =', v['v1ToV2DeltaOnlyComments'], ' deltaLines=', len(v['v1ToV2Delta']))
    print('  scopeLines =', v['v2ScopeLines'])
    print('  claimedNormalizedMatches =', v['claimedNormalizedMatches'])
    print('  normalizationAttempts =', json.dumps(v['normalizationAttempts'], indent=2))
print()
print('gitApply:')
for k,v in report['gitApply'].items(): print('  ', k, json.dumps(v, ensure_ascii=False))
print('WROTE checks/PATCH-VERIFY-R1.json')
