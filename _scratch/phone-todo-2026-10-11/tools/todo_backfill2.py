# -*- coding: utf-8 -*-
"""TODO 收尾：① 三处「手机侧 vX 待补装」陈旧行标注；② 暂停点插入「手机侧逐条定局表」。"""
import io

P = r'F:\workspace\pi-mobile\TODO.md'
EDITS = [
    ('  跨会话/历史运行聚合、per-run 子会话费用拆分未做；手机侧 v1.2.41 待补装（设备未接入）。',
     '  跨会话/历史运行聚合、per-run 子会话费用拆分未做；手机侧 v1.2.41 待补装（设备未接入）。\n'
     '  > 已更正（2026-10-11）：手机已补装 **v1.2.49 / 238**（设备拉回 base.apk 哈希 = releases）⇒ 本条「待补装」结清。'),
    ('      ③ 后台运行**全局 spawn/并发上限**仍在私有扩展 config（项目侧改不了）；④ per-run 费用拆分未做；⑤ 手机侧 v1.2.46 待补装；',
     '      ③ 后台运行**全局 spawn/并发上限**仍在私有扩展 config（项目侧改不了）；④ per-run 费用拆分未做；⑤ 手机侧 v1.2.46 待补装；\n'
     '      > 已更正（2026-10-11）：⑤ 已由 **v1.2.49** 覆盖（手机装机 + 哈希核对）⇒ 结清；③④ 仍开。'),
    ('      ③ 扩展 config 只暴露两个键（`maxSubagentSpawnsPer*` 等未上 UI）；④ 手机侧 v1.2.47 待补装。',
     '      ③ 扩展 config 只暴露两个键（`maxSubagentSpawnsPer*` 等未上 UI）；④ 手机侧 v1.2.47 待补装。\n'
     '      > 已更正（2026-10-11）：④ 已由 **v1.2.49** 覆盖 ⇒ 结清；③ 仍开。'),
    ('- ⏸️ **暂停原因**：用户取用手机（前台已切到其它 App）⇒ 不再做任何手机自动化操作。',
     '- ⏸️ **暂停原因**：用户取用手机（前台切到 `com.android.vending` / `com.anthropic.claude`）⇒ 不做任何手机自动化操作\n'
     '  （AGENTS §5.3⑥ 前台包名安全门：连续 3 轮复查均非本 App，脚本一律零输入退出）。\n'
     '\n'
     '### 手机侧逐条定局表（2026-10-11）\n'
     '\n'
     '| # | 项 | 状态 | 依据 |\n'
     '|---|---|---|---|\n'
     '| 1 | 补装（v1.2.37/41/46/47 待补装等） | ✅ 结清 | 手机 **v1.2.49 / 238**；设备 `pm path` → `base.apk` sha256 = `8DAD7FE5…FFAA` = `releases/` |\n'
     '| 2 | 冒烟（引擎 / 零成本样本 / 团队页 / 身份） | ✅ 通过 | 引擎**运行中**（前台 Service · 电池白名单 ✓ · 自检 1.8s ✓）；`smoke.txt`、`shots/300..302`；身份线由 A11 手机 22 套 + `IDENTITY-RECHECK.md` 22/22 Δ0 收口 |\n'
     '| 3 | B8 / **ISSUE-066**（安装对话框 helper 逐字断言） | ✅ PASS（v1.2.36 真机） | 本轮零设备复核：helper 文案与判据**仍一致**（`settings_page.dart:470`） |\n'
     '| 4 | B8 / **ISSUE-065**（清除语义 + 停引擎清空落点） | ⏳ **阻塞** | 手机引擎资产仍 `assetVersion 7`（内嵌 9）⇒ 扩展加载缺 jiti；待「重装引擎资产」后跑 `resume.py` |\n'
     '| 5 | **A17 底部导航** UNKNOWN | ✅ 结案 | v1.1.35 按用户决定**保留**（TODO 内已加结案留痕） |\n'
     '| 6 | **C4 残余**（进度弹窗截图） | ✅ 既定收口 | 人工 30 秒路径（弹窗不可自动化） |\n'
     '| 7 | **A8 手机侧导入 E2E** | ✅ 结案 | 2026-10-11 判定「明确放弃自动化」（三重依据，人工路径保留） |\n'
     '| 8 | 手机侧 E2E 复跑 | ⏳ 可选未做 | 与 #4 同批可跑（零成本路径：`/tree`、`/import` 回执） |\n'
     '\n'
     '⇒ **手机端只剩 #4（+可选 #8）**：资产升级一次即可全部清空。'),
]

with io.open(P, encoding='utf-8') as f:
    txt = f.read()

for old, new in EDITS:
    n = txt.count(old)
    print('命中 %d 次：%s' % (n, old[:44].replace('\n', ' ')))
    if n != 1:
        raise SystemExit('断言失败：期望命中 1 次')
    txt = txt.replace(old, new)

with io.open(P, 'w', encoding='utf-8', newline='') as f:
    f.write(txt)
print('TODO 收尾写入完成（4 处）')
