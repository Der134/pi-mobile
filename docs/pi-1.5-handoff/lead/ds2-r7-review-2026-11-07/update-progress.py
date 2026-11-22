from pathlib import Path

root = Path('F:/workspace/pi-mobile')
changes = root / 'CHANGELOG.md'
raw = changes.read_bytes()
newline = b'\r\n' if b'\r\n' in raw else b'\n'
split = raw.index(newline) + len(newline)
entry = '''
## 2026-11-07 — DS2-R7 独立复审

- **FACT**：R7 清单56项/实际57文件、APK ZIP及五份资产独立复核一致；三补丁check/apply后四产品后像一致，另补测试专用补丁后八后像全部复现。见[复审](docs/pi-1.5-handoff/lead/ds2-r7-review-2026-11-07/REVIEW.md)。
- **FACT**：真实EngineService受控边界复现清理观察失败/kill拒绝仍成功停止，另有父代时序选择算法红例；新增孤儿清理暂不接收。既有四文件58/60，readiness单独复跑22/22，analyze零问题；首次失败保留。
- **FACT**：元数据纠正与测试缺补丁已另存；复杂修复按[DS2-R8指令](docs/pi-1.5-handoff/lead/ds2-r7-review-2026-11-07/DS2-R8.md)继续。原封存、共享App及设备未修改，最终设备/稳定性仍开放。
'''
assert b'## 2026-11-07 ' not in raw
changes.write_bytes(raw[:split] + entry.replace('\n', newline.decode()).encode('utf-8') + raw[split:])
todo = root / 'TODO.md'
raw = todo.read_bytes()
newline = b'\r\n' if b'\r\n' in raw else b'\n'
anchor = '## 0. 当前阻塞'.encode() + newline
entry = '\n- [ ] **UNKNOWN：DS2-R7修订门**：R7仅接收部分证据；孤儿清理观察失败/kill拒绝仍成功与父代时序缺校验有独立红例，按[DS2-R8](docs/pi-1.5-handoff/lead/ds2-r7-review-2026-11-07/DS2-R8.md)修复；spawn间歇、原夹具独立身份连续三轮、导航fallback范围、平板功能/资源及正式恢复保持开放。原R7封存保留，闭合须同判据红绿和最终同字节证据。\n'
assert raw.count(anchor) == 1
todo.write_bytes(raw.replace(anchor, anchor + entry.replace('\n', newline.decode()).encode('utf-8'), 1))
