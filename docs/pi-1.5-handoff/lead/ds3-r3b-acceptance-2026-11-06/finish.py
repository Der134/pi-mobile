from pathlib import Path
import hashlib,json,zipfile
root=Path(__file__).parent
project=Path('F:/workspace/pi-mobile')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
d=json.loads((root/'DELIVERY.json').read_text());dest=Path(d['directory'])
m=json.loads((dest/'SHA256.json').read_text())
for reading in range(2):
    for rel,value in m['files'].items():
        if sha(root/rel)!=value or sha(dest/rel)!=value:raise ValueError('Receipt drift')
if sha(dest/'SHA256.json')!=d['manifestSha256'] or sha(Path(d['archive']))!=d['archiveSha256']:raise ValueError('Final archive drift')
with zipfile.ZipFile(d['archive']) as z:
    if z.testzip() is not None:raise ValueError('ZIP corrupt')
sources=json.loads((root/'INPUT-VERIFY.json').read_text())
for name,record in sources.items():
    folder=project/'docs/pi-1.5-handoff/deepseek-workers'/name
    if sha(folder/'SHA256.json')!=record['manifestSha256']:raise ValueError('Author seal changed')
    data=json.loads((folder/'SHA256.json').read_text())
    for rel,row in data['files'].items():
        if sha(folder/rel)!=row['sha256']:raise ValueError('Author member changed')
link='docs/pi-1.5-handoff/lead/ds3-r3b-acceptance-2026-11-06/README.md'
p=project/'CHANGELOG.md';before=p.read_bytes()
marker=b'# CHANGELOG.md';end=before.index(marker)+len(marker)
eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n';offset=end+len(eol)
text=('\n## 2026-11-06 — DS3-R3b宿主工具接收\n\n'
 '- **FACT**：R3b 128项/130实际、前身R3 118项/120实际完整双读匹配；leader独立封存后全重放130.770秒exit0、8/8门与九语义真，CLI78、元数据46、等价17、真实两请求10组18断言及37负例/20目标门/14红例均符合声明。51工具后像c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5与R3相同。[接收记录]('+link+')。\n'
 '- **FACT**：leader仅另存metadata负例意外异常不算成功拒绝的一文件窄修，check/apply/语法、精确helper三情形、实际非零1标记及新HTTP46/46通过；原八门与一文件overlay证据分层。旧“回收51.1MB”仅为并发卷差额，逻辑量单列；原封存不改，无需DS3-R3c。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106含100列明/101 ZIP成员，F/D双读及ZIP通过，DS5/DS6/DS-R三入口环境实跑通过。DS5不再等待DS3宿主返工，DS6阶段B仍等最终APK接收。设备、真实目视/运行中取消/晚帧/512K/subagent/正式恢复未关闭，134行状态不改；自有D根已归档校核后精确清理。\n')
added=text.replace('\n',eol.decode()).encode('utf8')
if link.encode() in before:
    if before[offset:offset+len(added)]!=added:raise ValueError('Existing receipt is not exact expected insertion')
    original=before[:offset]+before[offset+len(added):]
else:
    original=before;after=before[:offset]+added+before[offset:]
    if p.read_bytes()!=before:raise ValueError('Concurrent changelog edit')
    p.write_bytes(after)
updates=[{'file':'CHANGELOG.md','beforeSha256':hashlib.sha256(original).hexdigest(),'afterSha256':sha(p),'allPriorBytesRetained':True}]
p=project/'TODO.md';before=p.read_bytes()
old='DS3-R3修真实逐HTTP序号关联与有界等待、恢复进展/客户端响应验收。'.encode('utf8')
new=('DS3-R3b已按[宿主工具接收记录]('+link+')闭环，51后像可供DS6作最终包验收输入，设备/early语义/真实目视等仍缺证据。').encode('utf8')
if before.count(old)!=1:raise ValueError('Current DS3 TODO clause changed; no broad replacement')
after=before.replace(old,new,1)
if p.read_bytes()!=before:raise ValueError('Concurrent TODO edit')
p.write_bytes(after)
updates.append({'file':'TODO.md','beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':sha(p),'operation':'Exact current DS3 clause only; historical entries preserved'})
(root/'FINAL-CHECK.json').write_text(json.dumps({'receiptDoubleRead':'MATCH','zipIntegrity':'PASS','originalSealsUnchanged':True,'updates':updates},indent=2)+'\n',encoding='utf8')
print(json.dumps({'receiptDoubleRead':'MATCH','zipIntegrity':'PASS','originalSealsUnchanged':True,'updates':updates}))
