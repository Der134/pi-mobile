"""Insert only this review's progress and open gate; preserve all prior bytes."""
import hashlib
import json
from pathlib import Path

root = Path('F:/workspace/pi-mobile')
out = Path(__file__).parent
url = 'docs/pi-1.5-handoff/lead/ds1-ds3-review-v2-2026-11-06/'
changes = {
    'CHANGELOG.md': ('# CHANGELOG.md',
        '\n## 2026-11-06 — DS1/DS3第二轮审核与完整提示词修订\n\n'
        '- **FACT**：复现DS3两轮success编号冲突、错误工具/参数及外来FINAL漏检、E未知进程/重复卡仍通过；旧C/D/E继续停用，复杂修复交DS3，未当作设备或App产品缺陷通过。[' + '报告](' + url + 'REVIEW.md)。\n'
        '- **FACT**：leader更正测试候选补丁未证冷热缓存注释，并补封存验证门的输入实际哈希检查；错误期望哈希反例退出1，当前DS1/DS3及上一轮leader清单复核一致。240秒仍只是待复跑宿主预算，超时Future隔离继续开放。\n'
        '- **FACT**：DS5/DS6恢复完整旧验收门并明确16到新冻结输入切换、实现接收与设备关闭的等待区别；四份完整新版任务见[派发索引](' + url + 'DISPATCH.md)。DS2当前任务、DS4-R1实现继续，设备/正式恢复未关闭。\n'),
    'TODO.md': ('## 0. 当前阻塞',
        '\n- [ ] **UNKNOWN：DS1/DS3第二轮及最终组合门**：DS1补超时后真实Future/逐用例进程隔离与最终原断言；DS3修C/D/E假通过、同模式两轮身份冲突、完整工具/参数/终态绑定、重复卡、进程身份和终态截图。旧C/D/E停用；DS5只等必要实现/宿主交付接收后冻结，不等设备先关闭，DS6阶段B按新冻结清单执行。新版[完整派发索引](' + url + 'DISPATCH.md)和[审核](' + url + 'REVIEW.md)为这些后续任务入口；DS2/DS4原实现任务继续。\n')
}
records = []
for name, (marker, text) in changes.items():
    path = root / name
    before = path.read_bytes()
    needle = marker.encode('utf-8')
    if before.count(needle) != 1:
        raise ValueError('Missing or ambiguous insertion marker: ' + name)
    end = before.index(needle) + len(needle)
    eol = b'\r\n' if before[end:end+2] == b'\r\n' else b'\n'
    if not before[end:].startswith(eol):
        raise ValueError('Marker is not a full line: ' + name)
    if url.encode() in before:
        raise ValueError('This review is already registered: ' + name)
    insertion = text.replace('\n', eol.decode()).encode('utf-8')
    offset = end + len(eol)
    after = before[:offset] + insertion + before[offset:]
    if path.read_bytes() != before:
        raise ValueError('Concurrent progress edit: ' + name)
    path.write_bytes(after)
    actual = path.read_bytes()
    if actual != after or actual[:offset] + actual[offset+len(insertion):] != before:
        raise ValueError('Progress write verification failed: ' + name)
    records.append({'file': name, 'beforeSha256': hashlib.sha256(before).hexdigest(),
                    'afterSha256': hashlib.sha256(actual).hexdigest(),
                    'insertedBytes': len(insertion), 'allPriorBytesPreserved': True})
(out / 'PROGRESS-CHANGES.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(records, ensure_ascii=False))
