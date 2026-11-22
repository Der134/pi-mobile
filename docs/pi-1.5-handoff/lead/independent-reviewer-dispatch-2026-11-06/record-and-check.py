from pathlib import Path
import hashlib
import json
import zipfile

root=Path(__file__).parent
delivery=json.loads((root/'DELIVERY.json').read_text(encoding='utf8'))
dest=Path(delivery['directory'])
def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
manifest=json.loads((dest/'SHA256.json').read_text(encoding='utf8'))
for reading in range(2):
    for rel,value in manifest['files'].items():
        if sha(dest/rel)!=value or sha(root/rel)!=value:raise ValueError('Final dispatch drift')
if sha(dest/'SHA256.json')!=delivery['manifestSha256'] or sha(Path(delivery['archive']))!=delivery['archiveSha256']:
    raise ValueError('Final archive/manifest drift')
with zipfile.ZipFile(delivery['archive']) as z:
    if z.testzip() is not None:raise ValueError('Invalid ZIP')
    for rel,value in manifest['files'].items():
        if hashlib.sha256(z.read(rel)).hexdigest()!=value:raise ValueError('Final ZIP member drift')
p=Path('F:/workspace/pi-mobile/CHANGELOG.md');before=p.read_bytes()
link='docs/pi-1.5-handoff/lead/independent-reviewer-dispatch-2026-11-06/README.md'
if link.encode() in before:raise ValueError('Already registered')
marker=b'# CHANGELOG.md'
if before.count(marker)!=1:raise ValueError('Header ambiguous')
end=before.index(marker)+len(marker)
eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n'
if not before[end:].startswith(eol):raise ValueError('Header incomplete')
offset=end+len(eol)
text=('\n## 2026-11-06 — 新增独立DS审核员派发\n\n'
 '- **FACT**：按用户安排新增DS-R独立监督审查提示词，覆盖DS1–DS6及leader小修，限定只读审核/自有隔离复现/提出接收建议，不操作设备、不代作者改产品或批准发布；优先新DS1-R4/DS2-R4/DS3-R3，再审最终组合与设备证据。[完整提示词与入口]('+link+')。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106含6列明文件/7个ZIP成员，F/D双读及ZIP核验通过，审核员入口环境实跑exit0；原六worker派发包未改。这是角色派发验证，不是审核员已执行审查。\n')
added=text.replace('\n',eol.decode()).encode('utf8');after=before[:offset]+added+before[offset:]
if p.read_bytes()!=before:raise ValueError('Concurrent changelog edit')
p.write_bytes(after)
if p.read_bytes()!=after or after[:offset]+after[offset+len(added):]!=before:raise ValueError('Prior bytes changed')
record={'changelogBeforeSha256':hashlib.sha256(before).hexdigest(),'changelogAfterSha256':hashlib.sha256(after).hexdigest(),
 'priorBytesPreserved':True,'finalPackageDoubleRead':'MATCH','zipIntegrity':'PASS',
 'productChanges':0,'deviceOperations':0,'reviewerWasLaunched':False,
 'reusableLessons':'Independent audit must question test gates and actual byte identity, including leader patches; existing AGENTS rules suffice, no new permanent rule or memory change.'}
(root/'FINAL-CHECK.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(record,ensure_ascii=False))
