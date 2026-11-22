# 06 flat（现代纯平）第二轮比对 — 证据包（F-18 / F-19 / F-20）

> 用户指令（2026-10-08）：「继续，可以开始 06 了」。
> 交付版本：**v1.1.61 / 173**（双 flavor）；交付记录 `pipocket/releases/VERSIONS-v1.1.61.md`；
> 台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §06 第二轮（F-18…F-20）+ §1 S5。
> 本目录只增不删；PNG 不入库，`.py` 与 `README.md` 入库。

## 1. 结论（三处缺陷，全部真机复验）

| # | 缺陷 | 处置 | 复验（真机 v1.1.61） |
|---|---|---|---|
| **F-18** | 引擎日志块/自检块是**深板岩** `#1E293B`，稿是**强调蓝** `#1E88E5` + 白字 | `theme_specs.dart` 06：`codeBg #1E88E5` / `codeHead #1D4ED8`（与 07 同模式） | 日志块主色 = P3 `#4286DE` = sRGB `#1E88E5`（**逐字节**） |
| **F-19** | 危险色挂错按钮：引擎页「强制重启」红（稿中性）、聊天右栏「停止引擎」中性（稿红） | 引擎页去 `danger`；右栏 `danger: running` | 引擎页按钮区红占比 **0.0148→0.0000**（稿 0.0006）；右栏按钮栈 **0.0000→0.0099**（稿 0.0060） |
| **F-20** | 彩色 `codeBg` 文字不随亮度自适应（F-18 后工具卡展开输出**深字压蓝底、几乎不可读**） | `chat.dart`（`_toolLine` + `PiCodeBlock`）/ `engine_page.dart`（自检块）/ `mcp_page.dart`（两处）统一走 `codeBg.computeLuminance() < 0.5 ? 浅字 : 深字` | 展开输出 = 蓝底白字（可读）；自检块 = 蓝底白字 |

## 2. 本轮最重要的方法学事实：真机截图是 Display P3

`adb screencap` 返回**显示色域（P3）数值**，稿是 sRGB ⇒ 直接比色会给**所有饱和色**制造假缺陷。

| 令牌 | spec（sRGB） | sRGB→P3 换算 | 真机实测 | 判定 |
|---|---|---|---|---|
| accent | `#1E88E5` | `#4286DE` | `#4286DE` | ✅ 命中 |
| ok | `#43A047` | `#5D9E52` | `#5D9E52` | ✅ 命中 |
| error | `#E53935` | `#D3483E` | `#D3483E` | ✅ 命中 |
| codeBg（旧） | `#1E293B` | `#20293A` | `#20293A` | ✅ 命中 |
| pane/white | `#F8FAFC` / `#FFFFFF` | 不变 | 不变 | ✅ 中性色不受影响 |

首轮 06 报的「遥测块 Δ36 / Δ26 / Δ18」= **假缺陷**；P3 纠正后 **Δ0/1/1**。
脚本 `p3_probe.py`（正反矩阵 + 往返自检；注意 `p3_to_srgb` 必须先 clamp 再取 1/2.4 次幂，否则出 NaN）。

## 3. 脚本清单

| 脚本 | 作用 |
|---|---|
| `probe06.py` / `probe06b.py` | 关键区取色 + 放大并排（遥测/运行卡/KPI/日志块/按钮/工作区） |
| `p3_probe.py` | **P3→sRGB 纠正** + 纠正后的令牌比对（本目录的核心工具） |
| `red_audit.py` / `button_ink_audit.py` | 跨套「危险色」审计（红占比 / 末键 ink 判定） |
| `convention.py` | 把 6 套稿的按钮栈、工具卡拼图，目视判定体系约定 |
| `header_row2_scan.py` | 页头第 2 行胶囊底色段扫描（判定「上下文 0%」是否也是胶囊） |
| `verify_fix.py` / `verify_v61.py` | 改后真机复验（并排图 + 红占比 + 展开输出可读性） |
| `toolcard_check.py` | 打开含工具调用的会话并展开工具卡（可读性验证路径） |

## 4. 复现步骤（要点）

```powershell
# 0. 基线
adb shell settings get system font_scale     # 必须 1.0
adb shell wm size ; adb shell wm density     # 3200x2136 / 400 ⇒ DPR 2.5，1 稿像素 = 1dp
# 1. 切主题（语义反查）+ 抓三视口（含「滚到顶」的引擎页）
python tools/pass_r2.py 06 r2          # _scratch/scheme-sweep-2026-10-08/tools/
python tools/recap_top.py 06 r2fix2    # 引擎页回顶 + 4pane + 竖屏
# 2. 比色：真机先 P3→sRGB 再与稿比
python p3_probe.py
# 3. 复验改动
python verify_v61.py ; python verify_fix.py
```

> ⚠️ 抓图前注意页面**滚动位置**：本轮首次抓的引擎页保留了上一状态（滚到「已加载」段），
> 导致与稿顶部带错位比对、`cmp.py` 出现 Δ223 假区 —— 已由 `recap_top.py`（先回顶）修正。
