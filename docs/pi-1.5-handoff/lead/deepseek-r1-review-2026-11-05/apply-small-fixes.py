from pathlib import Path
import difflib,hashlib,json,subprocess
out=Path(__file__).resolve().parent;project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
rows=[]
def edit(owner,path,relative,old,new):
    before=path.read_bytes();eol='\r\n' if b'\r\n' in before else '\n'
    a=old.replace('\n',eol).encode('utf8');b=new.replace('\n',eol).encode('utf8')
    assert before.count(a)==1,relative
    after=before.replace(a,b);path.write_bytes(after)
    target=out/'small-fixes/files'/owner/relative;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(after)
    diff=''.join(difflib.unified_diff(before.decode('utf8').splitlines(True),after.decode('utf8').splitlines(True),fromfile='a/'+relative,tofile='b/'+relative))
    rows.append({'owner':owner,'path':relative,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'before':before,'after':after,'diff':diff})
edit('DS2-R1',work/'app-copy-fixed-entry/app/lib/engine_setup.dart','app/lib/engine_setup.dart',
    "    } catch (e) {\n      // 资产损坏/崩溃残留时唯一可行的恢复路径是重置重装；错误文案必须指向它，\n      // 否则用户只会看到一条无法自助解决的启动失败。\n      throw StateError('lens 资产准备失败（$e）；可在引擎页点「重置引擎资产」重新安装');",
    "    } catch (e, stack) {\n      // 资产损坏/崩溃残留时唯一可行的恢复路径是重置重装；错误文案必须指向它，\n      // 否则用户只会看到一条无法自助解决的启动失败。\n      Error.throwWithStackTrace(\n          StateError('lens 资产准备失败（$e）；可在引擎页点「重置引擎资产」重新安装'), stack);")
edit('DS3-R1',work/'ds3/tools/ds3r1/session_probe.py','tools/ds3r1/session_probe.py',
    '        if not value:\n            return None\n        try:\n            if value.endswith("Z"):',
    '        if isinstance(value, int) and not isinstance(value, bool):\n            return value\n        if not isinstance(value, str) or not value:\n            return None\n        try:\n            if value.endswith("Z"):')
edit('DS3-R1',work/'ds3/tools/ds3r1/archived_probe.py','tools/ds3r1/archived_probe.py',
    'PHONE = os.path.join(PROJECT, "docs", "pi-1.5-handoff", "lead", "direct-fixes", "phone")',
    'PHONE = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "fixtures"))')
edit('DS3-R1',work/'ds3/tools/ds3r1/archived_probe.py','tools/ds3r1/archived_probe.py',
    '    path = os.path.join(PHONE, name)',
    '    path = os.path.join(PHONE, "archived-" + name)')
# Combine two sequential edits of the same source into one patch from original bytes.
merged={}
for r in rows:
    k=(r['owner'],r['path'])
    if k not in merged:merged[k]=r
    else:merged[k]['after']=r['after'];merged[k]['afterSha256']=r['afterSha256']
commands=[]
for owner in ['DS2-R1','DS3-R1']:
    content='';base=work/('patch-'+owner);base.mkdir()
    for (who,rel),r in merged.items():
        if who!=owner:continue
        p=base/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(r['before'])
        content+=''.join(difflib.unified_diff(r['before'].decode('utf8').splitlines(True),r['after'].decode('utf8').splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
    patch=out/'small-fixes'/(owner+'-small.patch');patch.write_bytes(content.encode('utf8'))
    for opt in [['--check'],[]]:
        cmd=['git','-c','core.autocrlf=false','apply',*opt,str(patch)]
        r=subprocess.run(cmd,cwd=base,capture_output=True);assert r.returncode==0,r.stderr
        commands.append({'argv':cmd,'exit':r.returncode})
    for (who,rel),r in merged.items():
        if who==owner:assert (base/rel).read_bytes()==r['after']
meta=[{k:v for k,v in r.items() if k not in ['before','after','diff']} for r in merged.values()]
(out/'small-fixes/VERIFICATION.json').write_text(json.dumps({'scope':'Root small corrections only; original sealed deliveries unchanged','files':meta,'patchCommands':commands},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'changedFiles':len(meta),'patchCheckApply':True}))
