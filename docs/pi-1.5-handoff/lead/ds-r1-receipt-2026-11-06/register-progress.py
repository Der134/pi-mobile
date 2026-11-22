import hashlib
import json
from pathlib import Path

project=Path('F:/workspace/pi-mobile')
out=Path(__file__).parent
link='docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/README.md'
records=[]
updates={
 'CHANGELOG.md':('# CHANGELOG.md',
 '\n## 2026-11-06 — DS1–DS4新交付复审与R2续做\n\n'
 '- **FACT**：四份新交付123/82/468/210个列明成员双读匹配；DS1与DS3入口/判据尚不接收，DS2局部真实RPC/诊断接收但五工具只有错误，DS4运行字节条件接入但SDK/类型/机制补证继续开放。[完整审查](docs/pi-1.5-handoff/lead/ds-r1-receipt-2026-11-06/REVIEW.md)。\n'
 '- **FACT**：leader另存DS1退出/精确筛选候选（语法0、空筛选实际exit1）及DS2诊断severity更正投影，原封存不改；实际方法内存反例复现DS3断流未知转PASS及旧PID仍活却停止通过。没有设备或真实模型操作。\n'
 '- **FACT**：六份完整续做提示词与新D包已封存，31成员F/D双读一致、ZIP32成员完整性通过，六入口exit0。[本轮派发]('+link+')；D:/PiAndroidDispatch/pi-1.5-r1-review-20261106，完整哈希见同目录DELIVERY.json。正式设备/发布门未解除。\n'),
 'TODO.md':('## 0. 当前阻塞',
 '\n- [ ] **UNKNOWN：R1交付后的R2闭环**：使用[本轮DS1–DS6完整续做]('+link+')。DS1补真实硬超时/自己进程树；DS2补CLI发现、workspace/13工具、动态激活与恢复/资源/notice；DS3补未知转PASS、同阶段恢复重发、稳定观察、旧PID和截图换卡；DS4补SDK/类型/registry区分性反例及范围。DS5仅条件接入运行增量做隔离检查，DS6阶段B继续等最终包和合格脚本。下文旧派发记录为历史来源，不依据旧状态宣称完成。\n')}
for name,(marker,text) in updates.items():
    path=project/name
    before=path.read_bytes()
    if link.encode() in before: raise ValueError('Already registered: '+name)
    key=marker.encode()
    if before.count(key)!=1: raise ValueError('Marker mismatch: '+name)
    end=before.index(key)+len(key)
    eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n'
    if not before[end:].startswith(eol): raise ValueError('Not a header line')
    offset=end+len(eol)
    addition=text.replace('\n',eol.decode()).encode('utf-8')
    after=before[:offset]+addition+before[offset:]
    if path.read_bytes()!=before: raise ValueError('Concurrent edit')
    path.write_bytes(after)
    actual=path.read_bytes()
    if actual!=after or actual[:offset]+actual[offset+len(addition):]!=before: raise ValueError('Write mismatch')
    records.append({'file':name,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(actual).hexdigest(),'allPriorBytesPreserved':True})
(out/'PROGRESS-CHANGES.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print(json.dumps(records))
