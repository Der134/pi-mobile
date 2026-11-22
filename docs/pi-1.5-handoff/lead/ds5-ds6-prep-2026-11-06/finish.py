from pathlib import Path
import hashlib,json,zipfile
root=Path(__file__).parent;project=Path('F:/workspace/pi-mobile')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
d=json.loads((root/'DELIVERY.json').read_text());dest=Path(d['directory']);m=json.loads((dest/'SHA256.json').read_text())
for reading in range(2):
    for name,value in m['files'].items():
        if sha(root/name)!=value or sha(dest/name)!=value:raise ValueError('Receipt changed')
if sha(dest/'SHA256.json')!=d['manifestSha256'] or sha(Path(d['archive']))!=d['archiveSha256']:raise ValueError('Manifest/archive changed')
if {p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file()}!=set(m['files'])|{'SHA256.json'}:raise ValueError('Unlisted files')
with zipfile.ZipFile(d['archive']) as z:
    if z.testzip() is not None:raise ValueError('ZIP invalid')
    for name,value in m['files'].items():
        if hashlib.sha256(z.read(name)).hexdigest()!=value:raise ValueError('ZIP member changed')
for worker in ('DS5','DS6'):
    text=(dest/(worker+'.md')).read_text(encoding='utf8')
    if text.count('## 共用执行规范（本提示词已完整包含）')!=1 or (dest.as_posix()+'/Run-'+worker+'.cmd') not in text:
        raise ValueError('Incomplete or stale worker prompt')
    if '本轮立即执行' not in text or '阶段A后的依赖门' not in text:raise ValueError('Missing phase order')
fixed=json.loads((dest/'FIXED-INPUTS.json').read_text())
for dep in fixed['readOnlyDependencies']:
    if sha(Path(dep['path']))!=dep['sha256']:raise ValueError('Cross-package dependency changed')
p=project/'CHANGELOG.md';before=p.read_bytes()
link='docs/pi-1.5-handoff/lead/ds5-ds6-prep-2026-11-06/README.md'
if link.encode() in before:raise ValueError('Already recorded')
key=b'# CHANGELOG.md';end=before.index(key)+len(key)
eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n';offset=end+len(eol)
text=('\n## 2026-11-06 — DS2待交接期间DS5/DS6并行准备\n\n'
 '- **FACT**：新增[DS5/DS6阶段A完整派发]('+link+')：DS5先做隔离集成、宿主/构建/恢复准备；DS6先做平板真实采集链与同包矩阵准备。旧完整任务和所有安全/验收门保留，DS2必要实现接收→DS5最终冻结→leader接收→DS6阶段B。DS2-R4目录报告仍列13工具未执行，尚无本轮正式交接/复审，不作为已接收输入。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106 共66列明文件/67 ZIP成员，两次F/D哈希及ZIP核验一致，两入口实际环境验证exit0；原R3b与DS1接收包均未改。本次只准备提示词，未执行设备/模型或改共享App。\n')
added=text.replace('\n',eol.decode()).encode('utf8');after=before[:offset]+added+before[offset:]
if p.read_bytes()!=before:raise ValueError('Concurrent changelog edit')
p.write_bytes(after)
record={'deliveryDoubleRead':'MATCH','zipIntegrity':'PASS','prompts':2,'entryRuns':2,
 'changelogBeforeSha256':hashlib.sha256(before).hexdigest(),'changelogAfterSha256':sha(p),'previousChangelogBytesPreserved':True,
 'scope':'Phase A dispatch only; no App/device/model execution',
 'lesson':'Independent preparation can proceed in parallel while each dependency and final-byte identity gate stays explicit; existing project rules cover this.'}
(root/'FINAL-CHECK.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps(record))
