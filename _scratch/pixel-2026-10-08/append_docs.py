# 一次性脚本：追加 acceptance §19 与 progress phase-94（v1.1.20 收尾）
import io

REPO = r'F:\workspace\pi-mobile\pipocket'

acc_body = """
## 19. v1.1.20 PiPoC 方案像素级对齐（phase-94，2026-10-08）

> 用户要求「像素级复刻」，以 PiPoC（21）为样例逐处批注；对照 `renders/pipoc_*.png` 整改。
> 交付件：`releases/pipoc|pipog-v1.1.20-arm64-release.apk`。

| # | 批注项 | 处理 | 对照渲染图 | 结果 |
|---|--------|------|-----------|------|
| 1 | 设置页顶部「完全不对」 | 顶部改为**遥测三格条**（`PiPoC 遥测` + `3 智能体活跃` + RPC 延迟/APP 内存/MCP 生态） | `pipoc_tablet_portrait.png` | OK `_scratch/pixel-2026-10-08/03_top.png` |
| 2 | 引擎页顶部「完全不对」 | 同上（引擎页首屏遥测条） | `pipoc_tablet_wide_engine.png` | OK `cmp_engine.png` |
| 3 | 引擎页芯片「背景色完全不对」 | 计数芯片浅底；`MCP 服务 ×N` 强调实底（0 不渲染）；`信任已开启` 移入卡片标题行 | 同上 | OK `cmp_engine.png` |
| 4 | 聊天右栏「每行右对齐、不要换行」 | 运行时行单行 + 值右对齐 | `pipoc_tablet_wide_4pane.png` | OK `compare_chat.png` |
| 5 | 聊天右栏签名槽「完全不对」 | 改遥测条 | 同上 | OK 同上 |
| 6 | 输入区「没贴紧底部」 | 底边距 14→4；回底入口移到输入框上方 | 同上 | OK 同上 |
| 7 | 首行图标「图案/背景都不对」 | 团队胶囊 + 强调色方块徽标；复制图标改双页图形 | 同上 | OK 同上 |
| 8 | rail 图标「压根不对」 | 图标装入圆角方块（选中=主题浅底方块+主题色） | 同上 | OK 同上 |
| 9 | 导航项 | `MCP 协议生态` 加 `NEW` 徽标 + `(1.0.4)` 副行 | `pipoc_tablet_portrait.png` | OK |
| 10 | 数据真实性 | 遥测值为**真实测量**（RPC 往返 / 进程 RSS / MCP 数），**不复刻渲染图演示值**（D20） | `VERSIONS-v1.1.20.md` §3 | 注意：与稿中演示值不同（有意） |
"""

prog_body = """

---

## phase-94（2026-10-08）— PiPoC 方案像素级对齐（v1.1.20 / 132）

用户要求像素级复刻并以 PiPoC 为样例批注，本轮按 `renders/pipoc_*.png` 逐条整改：

1. **官方方案专属签名形态 `telemetry`**：`theme_signature.dart` 新增遥测三格条
   （标题行 `<方案名> 遥测` + 右上 `N 智能体活跃`；三格 RPC 延迟 / APP 内存 / MCP 生态），
   `pipoc`/`pipog` 由 chapter/mono 改映射到 `telemetry`。数值**真实测量**：
   `EngineViewModel.rpcMs`（`rpc()` 往返 Stopwatch）、`rssMb`（`ProcessInfo.currentRss`）、
   MCP 活跃/配置数；设置页在同一次 `_loadSignatureFacts` 里测 `get_state` 往返。
2. **芯片**：`MCP 服务 ×N`（引擎页）/`MCP 节点 ×N`（引擎栏）改强调色实底 + 白字，为 0 不渲染；
   `信任已开启` 移到卡片标题行右侧。
3. **运行时行**：`maxLines:1 + softWrap:false + 值右对齐`（修折行）。
4. **输入区贴底**：底边距 14→4，回底入口移到输入框上方。
5. **头部/rail**：团队胶囊 + 强调色方块徽标（`file_copy_outlined` 复制图标）；rail 图标圆角方块容器。
6. **设置导航**：`MCP 协议生态` 加 `NEW` 徽标 + `(1.0.4)` 副行。

- 交付：v1.1.19/131 为中间构建（产物删除），最终 **v1.1.20/132**，两机已安装。
- 闸门：analyze 0；逻辑测试 27/27。
- 口径：演示遥测不落实现（D20）——RPC 延迟/内存/MCP 显示真实值（388–849ms / 354–358MB / —）。

### 关联

- 交付：`releases/VERSIONS-v1.1.20.md`；验收：`docs/acceptance.md` §19；决策：根 `DECISIONS.md` D20
- 证据：`_scratch/pixel-2026-10-08/`（`compare_chat.png`、`cmp_engine.png`、`03_top.png`）
"""

p1 = REPO + r'\docs\acceptance.md'
s = io.open(p1, encoding='utf-8').read()
s = s + acc_body
io.open(p1, 'w', encoding='utf-8', newline='\n').write(s)

p2 = REPO + r'\docs\progress.md'
t = io.open(p2, encoding='utf-8').read()
t = t + prog_body
io.open(p2, 'w', encoding='utf-8', newline='\n').write(t)
print('docs appended')
