from pathlib import Path
import difflib,hashlib,json,subprocess,zipfile
out=Path(__file__).resolve().parent;project=out.parents[3]
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
repo=work/'static-copy';repo.mkdir()
source=project/'docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
with zipfile.ZipFile(source) as z:
    assert z.testzip() is None
    assert all(not Path(n).is_absolute() and '..' not in Path(n).parts and not n.endswith('.keystore') and Path(n).name!='auth.json' for n in z.namelist())
    z.extractall(repo)
checks=[]
for name in ['aggregate-product.patch','aggregate-tests.patch']:
    patch=project/'docs/pi-1.5-handoff/C4-R2/hint-fix'/name
    for option in [['--check'],[]]:
        cmd=['git','-c','core.autocrlf=false','apply',*option,str(patch)]
        p=subprocess.run(cmd,cwd=repo,capture_output=True)
        checks.append({'argv':cmd,'exit':p.returncode,'stderr':p.stderr.decode('utf8',errors='replace')})
        assert p.returncode==0
path=repo/'app/lib/ui/engine_page.dart';before=path.read_bytes();after=before
changes=[('· web-access 0.46.0：web-activity 为字符串数组 widget，按 widgetKey 显示','· web-access 0.46.0：RPC 默认不发送活动组件，检索结果见工具卡'),('· subagents 0.84：异步快照以 PI_SUBAGENT_ASYNC_JSON 前缀帧传输','· subagents 0.84：异步状态与结果从运行目录读取，见异步任务视图')]
for old,new in changes:
    a=old.encode('utf8');b=new.encode('utf8');assert after.count(a)==1;after=after.replace(a,b)
path.write_bytes(after)
fixed=out/'small-fix';(fixed/'files/app/lib/ui').mkdir(parents=True,exist_ok=True)
(fixed/'files/app/lib/ui/engine_page.dart').write_bytes(after)
diff=''.join(difflib.unified_diff(before.decode('utf8').splitlines(True),after.decode('utf8').splitlines(True),fromfile='a/app/lib/ui/engine_page.dart',tofile='b/app/lib/ui/engine_page.dart'))
(fixed/'static-capabilities.patch').write_bytes(diff.encode('utf8'))
path.write_bytes(before)
for option in [['--check'],[]]:
    cmd=['git','-c','core.autocrlf=false','apply',*option,str(fixed/'static-capabilities.patch')]
    p=subprocess.run(cmd,cwd=repo,capture_output=True)
    checks.append({'argv':cmd,'exit':p.returncode,'stderr':p.stderr.decode('utf8',errors='replace')});assert p.returncode==0
assert path.read_bytes()==after
result={'source':str(repo),'changes':changes,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'patchSha256':hashlib.sha256((fixed/'static-capabilities.patch').read_bytes()).hexdigest(),'changedProductLines':2,'commands':checks,'status':'Text correction only; no functional or device acceptance'}
(fixed/'VERIFICATION.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'repo':str(repo),'changedLines':2,'patchVerified':True}))
