from pathlib import Path
import difflib,hashlib,json,shutil,subprocess,tempfile,zipfile
out=Path(__file__).resolve().parent
project=out.parents[4]
work=Path(json.loads((out/'WORK.json').read_text())['root'])
tree=work/'delivery';original=project/'docs/pi-1.5-handoff/deepseek-workers/DS3-R2'
candidate=out/'candidate';candidate.mkdir(exist_ok=True)
for name in ['tools','fixtures']:
    shutil.copytree(tree/name,candidate/name,dirs_exist_ok=True)
shutil.copyfile(tree/'device-config.sample.json',candidate/'device-config.sample.json')
(candidate/'README.md').write_text('''# DS3 direct closeout script candidate

**FACT**：本候选要求同一最终debug APK提供隐藏本地`/probe-state <nonce>`；它由App实际EngineService查询get_state/get_tree，仅把白名单身份写到私有`files/ds6-current-state.json`。正式消息之前核新nonce、当前faux模型、当前单session及活动leaf；不得以发送后绑定代替发送前确认。

先在独立debug App中选定本轮专用新建空会话。每个全新case使用新空会话和新gate/evidence目录；同一case的resume继续同一session。不要在已有用户会话试验。配置相对路径按本候选根解释，建议DS6全部填绝对路径。`fakeProvider/fakeModel`须来自已准备的本地faux配置，不猜真实模型。

**FACT**：脚本不枚举全部session；只读实际App响应确认的路径。探针是本地命令，不是模型请求；审计区分localProbe、modelSend和原始总tap。恢复若出现意外草稿，阻断并保留，不会清除。

**UNKNOWN**：真实手机/平板A/B、页面截图、生命周期和185.17秒归因仍须root用同一冻结APK验证。候选仅有本机实际入口/fake transport证据；完整结果见上级REPORT.md。

执行例：`python -B -m ds3r1.cli case-a --config <absolute-config> --tag <unique-tag>`，模块搜索路径设为本候选tools目录。截图暂停后真正看图，再以相同身份`--resume --approve-visual <sha>`继续。case-b显式指定direct或bottom；每个新case先建新空会话。

**FACT**：上游DS3-R2曾在PowerShell 5.1签名策略拒绝后换pwsh 7运行。本轮不据此称策略已解决、不重试该wrapper；CLI跨进程和AST范围分列。严禁改ExecutionPolicy或换壳绕过拒绝。
''',encoding='utf8')
changed=[];patch=''
for path in sorted((tree/'tools').rglob('*')):
    if not path.is_file():continue
    rel=path.relative_to(tree).as_posix();before=(original/rel).read_bytes();after=path.read_bytes()
    if before==after:continue
    diff=difflib.unified_diff(before.decode('utf8').splitlines(True),after.decode('utf8').splitlines(True),fromfile='a/'+rel,tofile='b/'+rel)
    for line in diff:
        patch+=line if line.endswith('\n') else line+'\n\\ No newline at end of file\n'
    changed.append({'path':rel,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'bytes':len(after)})
assert len(changed)==8,len(changed)
patch_path=out/'DS3-direct-on-R2.patch';patch_path.write_bytes(patch.encode('utf8'))
check=Path(tempfile.mkdtemp(prefix='patch-check-',dir=work))
for row in changed:
    p=check/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((original/row['path']).read_bytes())
commands=[]
for options in [['--check'],[]]:
    cmd=['git','-c','core.autocrlf=false','apply',*options,str(patch_path)]
    r=subprocess.run(cmd,cwd=check,capture_output=True);commands.append({'argv':cmd,'cwd':str(check),'exit':r.returncode,'stderr':r.stderr.decode(errors='replace')});assert r.returncode==0,r.stderr
for row in changed:assert (check/row['path']).read_bytes()==(candidate/row['path']).read_bytes()
rows=[{'path':p.relative_to(candidate).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(candidate.rglob('*')) if p.is_file() and p.name!='SHA256.json']
(candidate/'SHA256.json').write_text(json.dumps({'count':len(rows),'rows':rows,'selfIncluded':False},ensure_ascii=False,indent=2),encoding='utf8')
archive=out/'candidate-script-source.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(candidate.rglob('*')):
        if p.is_file():z.write(p,p.relative_to(candidate).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None
meta={'productPatch':False,'sourceBase':'DS3-R2 sealed delivery','changedFiles':changed,'patchSha256':hashlib.sha256(patch_path.read_bytes()).hexdigest(),'patchCommands':commands,'afterImagesMatched':len(changed),'candidateManifestSha256':hashlib.sha256((candidate/'SHA256.json').read_bytes()).hexdigest(),'sourceZipSha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'sourceZipBytes':archive.stat().st_size}
(out/'PATCH-VERIFICATION.json').write_text(json.dumps(meta,indent=2),encoding='utf8')
print(json.dumps({'changedFiles':len(changed),'checkApplyAndBytes':True,'sourceZipSha256':meta['sourceZipSha256'],'candidate':str(candidate)}))
