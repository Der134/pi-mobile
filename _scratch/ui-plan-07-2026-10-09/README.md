# 07 dimensional（多维分层）第二轮比对 — 证据包（F-22）

> 用户指令（2026-10-09）：「继续下一个设计主题」（06 之后 = **07**）。
> 交付版本：**v1.1.64 / 176**（双 flavor）；交付记录 `pipocket/releases/VERSIONS-v1.1.64.md`；
> 台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §07 第二轮。
> 本目录只增不删；PNG 不入库，`.py` 与 `README.md` 入库。

## 1. 结论

| # | 缺陷 / 事项 | 处置 | 复验 |
|---|---|---|---|
| **F-22** | 「内嵌引擎自检」提示行**空态被画成 codeBg 实底块**（07 = 蓝块） | 空态改纯文本（`t.text2`）；有输出时仍用 codeBg 容器（F-20 亮度自适应） | 该区主色 **#2463EB 56% → #FFFFFF 47%**（稿 = 卡面白） |
| F-21 复验 | 页头三项指标贴右框（v1.1.63 的共享修复） | — | 真机 **19.2dp** / 稿 19.0dp ✅ |
| F-19 复验 | 危险色位置（引擎页三键中性 / 右栏停止引擎红） | — | 一致 ✅ |
| 澄清 | 首轮记的「输入区 Δ32 / 模型键 Δ39」 | **取色假缺陷**（取样落在渐变边 / 压在白字上） | P3 纠正 + 换点后 **Δ0–1** |

**根因（F-22）**：稿的三套 portrait（06/07/21）在自检提示处**无实底**——
逐行采样 y 855–883 全为 `#FFFFFF`（无填充、无边框），ink ≈ `t.text2`；
彩色实底只出现在**引擎日志**块（y 559–633）。而 `_probeCard` 无条件套 `codeBg` 容器。

## 2. 方法（本轮新增工具）

| 工具 | 作用 |
|---|---|
| `tools/p3cmp.py` | **通用 P3 纠对比色**：`p3_to_srgb()` 可 import；CLI 跑一套的探针表 |
| `tools/region_metrics.py` | P3 纠正后的 6×4 分区色差（用**固定状态栏偏移**，避免 engine/portrait 稿无 rail 导致地标对齐失败） |
| `probe07.py` / `probe07b.py` / `probe07c.py` | 栅格取色 + 放大并排（输入区 / 模型键 / 会话卡 / 日志块 / 工作区 / 页头 / 会话栏） |
| `verify_f22.py` | 改前/改后 + 稿 三者并排 + 自检卡区主色占比 |

**本轮两条方法学提醒**（已并入判据）：
1. **P3 纠正后**再比色（否则饱和色全是假缺陷）——见台账 §1 S5；
2. **取样点必须落在大片平坦区**：首轮的「输入区 Δ32」取在渐变边、「模型键 Δ39」取在白字上，
   两者都被 P3 纠正 + 换点推翻。定点采样前先用栅格取色确认元素边界。

## 3. 复现

```powershell
python tools/pass_r2.py 07 r2          # 切主题（语义反查）+ 三视口
python tools/recap_top.py 07 r2fix     # 回顶版（4pane / engine / portrait）
python tools/review_r2.py 07 r2fix     # R1–R4 复核包
python tools/cmp.py 07                 # 布局对齐比对（SWEEP_PHASE=r2fix）
python tools/p3cmp.py 07 r2fix         # P3 纠对比色
python tools/region_metrics.py 07 r2fix
python verify_f22.py                   # 本目录：F-22 复验与交付图
```
