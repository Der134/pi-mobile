"""Add the current leader receipt without rewriting any prior document bytes."""
from pathlib import Path
import hashlib
import json

project=Path('F:/workspace/pi-mobile')
root=Path(__file__).parent
link='docs/pi-1.5-handoff/lead/ds3-r2-receipt-2026-11-06/README.md'
updates={
 'CHANGELOG.md':('# CHANGELOG.md',
 '\n## 2026-11-06 — DS1/2/3/4接收复核与D盘最终派发\n\n'
 '- **FACT**：DS1-R3清单275、DS2-R3清单11、DS4-R2清单124及DS3-R2清单397逐项双读匹配。DS4同字节运行/已测SDK范围条件接收；DS1 Job启动/握手/终态门、DS2源码/解包/运行包缺口及DS3真实请求序号/等待与恢复假通过仍阻断。[完整审查](docs/pi-1.5-handoff/lead/ds3-r2-receipt-2026-11-06/REVIEW.md)。\n'
 '- **FACT**：leader另存DS1出口、DS2 Dart语法/目录候选、DS4直接输入预检与SDK断言、DS3自有重跑目录小修，各自验证范围随报告；DS3目录修后实跑16项通过、原CLI41模拟复跑与失败恢复假通过反例已独立归档，不代表App/设备验收。共享App与原封存未写入，无设备/真实模型操作。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2含176列明文件/177实际成员，F/D双读及ZIP成员一致，六入口环境实跑通过；ZIP SHA256=e460280253d1a2224d48f7525a0c6b4bbb98fec22864c5492da8f4143bdd1fb9。六会话提示词含完整规范；DS1-R4、DS2-R4、DS3-R3并行，DS4不再返工，DS5准备、DS6仅平板阶段A先行。[派发入口]('+link+')。\n'),
 'TODO.md':('## 0. 当前阻塞',
 '\n- [ ] **UNKNOWN：当前一期实施/验收门**：按[六会话当前派发]('+link+')继续。DS1-R4补Job启动/握手/权威计数与异常收尾；DS2-R4修实际产品源码/受管工具生命周期、tgz根/NOTICE/堆双通道并真构建13工具；DS3-R3修真实逐HTTP序号关联与有界等待、恢复进展/客户端响应验收。DS4已测SDK范围条件接收。DS5先集成已接收部分，必要实现通过后新冻结；DS6阶段B等最终包及合格脚本，当前仅平板阶段A可先行。缺最终同包/手机/正式覆盖恢复/外部授权证据，不提升134行状态。\n')}
records=[]
for name,(marker,text) in updates.items():
    p=project/name;before=p.read_bytes()
    if link.encode() in before:raise ValueError('Already registered')
    key=marker.encode();
    if before.count(key)!=1:raise ValueError('Header not unique: '+name)
    end=before.index(key)+len(key)
    eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n'
    if not before[end:].startswith(eol):raise ValueError('Header not complete')
    offset=end+len(eol);added=text.replace('\n',eol.decode()).encode('utf8')
    after=before[:offset]+added+before[offset:]
    if p.read_bytes()!=before:raise ValueError('Concurrent document edit')
    p.write_bytes(after)
    if p.read_bytes()!=after or after[:offset]+after[offset+len(added):]!=before:raise ValueError('Prior bytes not preserved')
    records.append({'file':name,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'allPriorBytesPreserved':True})
(root/'PROGRESS-CHANGES.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(json.dumps(records,ensure_ascii=False))
