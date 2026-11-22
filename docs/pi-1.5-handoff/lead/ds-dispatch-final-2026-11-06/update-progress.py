import hashlib
import json
from pathlib import Path

project = Path('F:/workspace/pi-mobile')
out = Path(__file__).parent
link = 'docs/pi-1.5-handoff/lead/ds-dispatch-final-2026-11-06/README.md'
blocks = {
    'CHANGELOG.md': ('# CHANGELOG.md',
        '\n## 2026-11-06 — D盘最终DS派发包与DS2交付复审\n\n'
        '- **FACT**：按AGENTS §5.8生成DS1–DS6完整最终提示词、6个D盘启动入口及环境检查；耐久目录D:/PiAndroidDispatch/pi-1.5-final-20261106，ZIP同级。六入口实跑exit0，子进程临时路径为D盘，21成员F/D双读一致、ZIP22成员完整性和逐项hash通过。[最终派发入口]('+link+')；完整ZIP哈希见同目录DELIVERY.json。\n'
        '- **FACT**：保留历史封存，修正新旧输出目录、相对材料路径、DS3实际交付等待条件、旧脚本TEMP覆盖与cmd复杂参数规则。新增DS2接收勘误，74清单成员双读匹配；Android隐藏项/marker时间及语法归类/中间统计缺口交DS2-R1，最终同包设备仍归DS6。\n'
        '- **UNKNOWN**：13工具/真实语言服务、schema实际消费者修复、最终组合、平板/手机与正式覆盖恢复等仍需worker对应证据；派发包完成不改变这些状态。\n'),
    'TODO.md': ('## 0. 当前阻塞',
        '\n- [ ] **UNKNOWN：最终DS派发执行门**：后续统一使用[D盘最终DS1–DS6提示词]('+link+')（D:/PiAndroidDispatch/pi-1.5-final-20261106）。DS1超时Future隔离、DS2-R1专用模拟器真实RPC/13工具/LSP及来源和回读、DS3判据与CLI、DS4 schema消费者、DS5最终组合恢复配对、DS6同包平板矩阵分别闭环；原旧版为历史来源，不再直接派发。DS2新交付局部接收及勘误见同目录DS2-RECEIPT.md。\n')
}
records = []
for name,(marker,block) in blocks.items():
    path = project/name
    before = path.read_bytes()
    if link.encode() in before:
        raise ValueError('Already updated: '+name)
    key = marker.encode()
    if before.count(key)!=1:
        raise ValueError('Ambiguous marker: '+name)
    end = before.index(key)+len(key)
    eol = b'\r\n' if before[end:end+2]==b'\r\n' else b'\n'
    if not before[end:].startswith(eol):
        raise ValueError('Marker not line: '+name)
    offset = end+len(eol)
    added = block.replace('\n',eol.decode()).encode('utf-8')
    after = before[:offset]+added+before[offset:]
    if path.read_bytes()!=before:
        raise ValueError('Concurrent document edit: '+name)
    path.write_bytes(after)
    actual = path.read_bytes()
    if actual!=after or actual[:offset]+actual[offset+len(added):]!=before:
        raise ValueError('Prior bytes were altered: '+name)
    records.append({'file':name,'before':hashlib.sha256(before).hexdigest(),
                    'after':hashlib.sha256(actual).hexdigest(),'insertedBytes':len(added),'allPriorBytesPreserved':True})
(out/'PROGRESS-CHANGES.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print(json.dumps(records))
