from pathlib import Path
import hashlib
import json

out=Path(__file__).resolve().parent
project=out.parents[3]
entries={
 'CHANGELOG.md':'''## 2026-11-06 — DS4-after-lead16回源复审与交接小修

- **FACT**：原DS4的101项清单双读匹配；发现原P2/P4/P7/P8用了未打包dist/cli.js，leader按原断言补实际dist/bundle/cli.js复跑：加载15、powerline21、web14、ask/todo/协议21项均通过；MCP6项和App新帧桥接通过。[复审与原始证据](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md)。
- **FACT**：直接提供4份更正版/可应用文档补丁：schema-001单行与0–8反例分开、设备资产从APK取/支持目录读marker及实文件、包名精确比较、47→50/P7 13→14及TEMP未证归因；原封存不改，无产品补丁或设备操作，134表owner/status未改。
- **FACT**：实际bundle复现registry元数据未达、vocabulary工具执行0；leader选择逐工具schemaDocuments完整包装/校验链，显式registry先绕过旧缓存，保留既有formats策略。实现仍开放，完整[DS4-R1及DS5/DS6回交提示词](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/DISPATCH.md)已写好，未自动发会话。
- **UNKNOWN**：schema新接口/新bundle、设备、13工具、异步终态及正式恢复等仍须对应worker补证；本次只接收宿主证据和调查，不作发布/设备通过。

''',
 'TODO.md':'''- [ ] **UNKNOWN：DS4 schema完整消费链**：宿主证据已由leader回源接收并补实际bundled CLI复跑；当前注册表仍不能通过完整工具链。按[DS4-R1完整提示词](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/DS4-R1.md)实现逐工具schemaDocuments、两个包装投影与缓存隔离，保留默认formats策略；DS5只接新窄增量，DS6用[修正设备清单](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/corrected/DS6-DEVICE-STEPS.md)，不得把9反例当134表9行。完整结论见[复审](docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/REVIEW.md)，现有正式/设备门不解除。

'''}
records=[]
for name,entry in entries.items():
    p=project/name
    before=p.read_bytes()
    assert entry.splitlines()[0].encode() not in before
    if name=='CHANGELOG.md':index=before.index(b'## ')
    else:
        index=before.index(b'\n',before.index('## 0. 当前阻塞'.encode()))+1
        if before[index:index+2]==b'\r\n':index+=2
        elif before[index:index+1]==b'\n':index+=1
    eol=b'\r\n' if b'\r\n' in before[:index+40] else b'\n'
    insertion=entry.encode().replace(b'\n',eol)
    after=before[:index]+insertion+before[index:]
    p.write_bytes(after)
    assert after[:index]==before[:index] and after[index+len(insertion):]==before[index:]
    records.append({'path':name,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'allExistingBytesPreserved':True})
(out/'ROOT-DOCUMENT-CHANGES.json').write_text(json.dumps(records,indent=2),encoding='utf-8')
print(json.dumps({'rootDocuments':len(records),'existingBytesPreserved':True}))
