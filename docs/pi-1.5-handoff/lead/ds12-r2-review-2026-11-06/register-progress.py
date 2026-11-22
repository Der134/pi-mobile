import hashlib
import json
from pathlib import Path

project=Path('F:/workspace/pi-mobile')
out=Path(__file__).parent
link='docs/pi-1.5-handoff/lead/ds12-r2-review-2026-11-06/README.md'
updates={
 'CHANGELOG.md':('# CHANGELOG.md',
 '\n## 2026-11-06 — DS1/DS2 R2复核与R3派发\n\n'
 '- **FACT**：DS1清单265项与DS2清单41项双读匹配，当前最终封存绑定有效；八类出口/真实资产单例及直接CLI搜索修改恢复按局部范围接收。DS1 PID首次归属/查询有效性仍有漏洞，DS2尚无消费者修复产品补丁，不作整体通过。[审查](docs/pi-1.5-handoff/lead/ds12-r2-review-2026-11-06/REVIEW.md)。\n'
 '- **FACT**：leader另存根exit缺失/非零拒绝候选，Parser0，原尾部root99→0反例、修后99/null→6及0→0已测；没有真实CIM/kill/设备操作。DS1-R3补进程安全，DS2-R3获明确隔离实现授权并补NOTICE候选，DS5/6保留最终门。[完整续做]('+link+')。\n'
 '- **FACT**：D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106包25成员F/D双读匹配，ZIP26成员完整性通过，4个入口环境实跑exit0；完整哈希在DELIVERY.json。DS3/4本轮不重发，产品/发布验收状态不提升。\n'),
 'TODO.md':('## 0. 当前阻塞',
 '\n- [ ] **UNKNOWN：DS1/DS2 R3实施门**：本轮R2复审后按[完整续做]('+link+')执行。DS1根exit小门已另存，但父PID同代归属/查询有效性/短父子树仍需修复，入口未准作标准调度；DS2必须实际修通lens绝对路径发现、合法workspace/13工具/惰性激活/恢复及默认资源，并补对应分发NOTICE，不再仅交方案。DS5/6按新接收条件；DS3/4继续此前任务。\n')}
records=[]
for name,(marker,text) in updates.items():
    path=project/name
    before=path.read_bytes()
    if link.encode() in before: raise ValueError('Already registered')
    key=marker.encode()
    if before.count(key)!=1: raise ValueError('Header ambiguous')
    end=before.index(key)+len(key)
    eol=b'\r\n' if before[end:end+2]==b'\r\n' else b'\n'
    if not before[end:].startswith(eol): raise ValueError('Header not full line')
    offset=end+len(eol)
    added=text.replace('\n',eol.decode()).encode('utf-8')
    after=before[:offset]+added+before[offset:]
    if path.read_bytes()!=before: raise ValueError('Concurrent root document edit')
    path.write_bytes(after)
    if path.read_bytes()!=after or after[:offset]+after[offset+len(added):]!=before: raise ValueError('Write verification failed')
    records.append({'file':name,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'allPriorBytesPreserved':True})
(out/'PROGRESS-CHANGES.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print(json.dumps(records))
