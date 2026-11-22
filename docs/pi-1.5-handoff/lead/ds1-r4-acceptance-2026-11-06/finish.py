from pathlib import Path
import hashlib,json,zipfile
root=Path(__file__).parent
project=Path('F:/workspace/pi-mobile')
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
d=json.loads((root/'DELIVERY.json').read_text());dest=Path(d['directory'])
manifest=json.loads((dest/'SHA256.json').read_text())
for reading in range(2):
    for rel,value in manifest['files'].items():
        if sha(dest/rel)!=value or sha(root/rel)!=value:raise ValueError('Final delivery drift')
if sha(Path(d['archive']))!=d['archiveSha256'] or sha(dest/'SHA256.json')!=d['manifestSha256']:raise ValueError('Archive drift')
with zipfile.ZipFile(d['archive']) as z:
    if z.testzip() is not None:raise ValueError('ZIP corrupt')
link='docs/pi-1.5-handoff/lead/ds1-r4-acceptance-2026-11-06/README.md'
changes=[]
p=project/'CHANGELOG.md';before=p.read_bytes()
if link.encode() in before:raise ValueError('Already registered')
key=b'# CHANGELOG.md';end=before.index(key)+len(key)
eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n';offset=end+len(eol)
text=('\n## 2026-11-06 — DS1-R4宿主调度范围接收\n\n'
 '- **FACT**：DS1-R4 770项与DS-R-02 44项完整清单双读匹配；leader按宿主侧所有运行强制Job、一安装用例一进程范围接收。复跑脚本误杀风险、启动run-info写拒绝即时收尾及时间/expected/checks/路径小错已另存窄修，不改原封存或共享App。[接收与交接]('+link+')。\n'
 '- **FACT**：leader后像7923a87f195505de8e3b29baa39adde884f758f0f33d56ed872276be0b90ba80定向验证：故障15/59、真实受控PartB 7/23、kill-on-close六断言、实际IO拒绝exit8/零业务帧/清理确认；完整PartA/资产单例/九文件未在新字节重跑，设备/性能未通过。过程失败保留，D自有根已核归属清理。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106含248列明文件/249 ZIP成员，双读及ZIP通过，两入口环境通过；DS5可使用已接收工具，DS-R只需定向复审小修，DS1无需为小错重跑整轮。ACL仅只读取证，事前授权/脚本来源需原会话证据，不自动回滚或追认，DS2/3/最终发布门不变。\n')
added=text.replace('\n',eol.decode()).encode('utf8');after=before[:offset]+added+before[offset:]
if p.read_bytes()!=before:raise ValueError('Concurrent changelog edit')
p.write_bytes(after)
changes.append({'file':'CHANGELOG.md','beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':sha(p),'operation':'add new scoped receipt; all prior bytes retained'})
p=project/'TODO.md';before=p.read_bytes()
old='DS1-R4补Job启动/握手/权威计数与异常收尾；'.encode('utf8')
new=('DS1-R4宿主Job必需调度已按[接收记录]('+link+')接收，DS5采用leader小修后像，完整九文件/设备/性能仍待证；').encode('utf8')
if before.count(old)!=1:raise ValueError('Current TODO receipt target changed; no broad replacement')
after=before.replace(old,new,1)
if p.read_bytes()!=before:raise ValueError('Concurrent TODO edit')
p.write_bytes(after)
changes.append({'file':'TODO.md','beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':sha(p),'operation':'replace exact current DS1 clause only; historical entries retained'})
(root/'PROGRESS-CHANGES.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps({'finalPackageDoubleRead':'MATCH','zipIntegrity':'PASS','changes':changes},ensure_ascii=False))
