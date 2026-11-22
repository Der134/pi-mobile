# 08 softui（新拟态进化）第二轮比对 — 证据包（F-23 / F-24 / F-25）

> 用户指令（2026-10-09）：「继续08」。
> 交付版本：**v1.1.65 / 177**（双 flavor）；交付记录 `pipocket/releases/VERSIONS-v1.1.65.md`；
> 台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §08 第二轮。
> 本目录只增不删；PNG 不入库，`.py` 与 `README.md` 入库。

## 1. 结论：三处中性面令牌误用（同一根因族）

| # | 缺陷 | 根因 | 处置（真机复验） |
|---|---|---|---|
| **F-23** | 遥测三块**与画布同色**（只剩阴影） | 08 skin 用 `blockColors: [t.bgRaised×3]`，本套 `card == canvas == #EDF1F7`；稿遥测条实底 **#E2E8F0** ≈ 本套 `pane` #E4E9F2（Δ2） | 改 `t.bgSide`：`#EDF1F7` → **#E4E9F2** ✅ |
| **F-24** | 工作区路径框**变粉** | `_workdirCard` 用 `t.bgSoft` = 本套 `soft` #FDE2E4；稿该框 **#DBE1EC** = 本套 `paneAlt`（05/06/07/08/16 五套实测 ≈ paneAlt） | 改 `t.bgPanel`：`#FEE2E4`(96%) → **#DBE1EC**(96%) ✅ |
| **F-25** | 输入区「＋」圆钮**变粉** | `_circleButton` 中性态用 `t.bgSoft`；稿 9 套审计该圆为**中性面**（canvas Δ0 于 07/12/16/21/22、card Δ0 于 05/08） | 中性态改 `t.bg`：`#FEE2E4` → **#EDF1F7** = 稿 ✅ |

**根因一句话**：把 **accent-soft（`soft`）当成中性面**用了；08 的 `soft` 是暖粉 `#FDE2E4`，
于是「工作区框 / ＋圆钮」两处中性面全变粉；遥测块则反向——用了与画布同色的 `card`。

## 2. 方法（本轮新增）

| 工具 | 作用 |
|---|---|
| `tools/norm_pair.py` | **engine / portrait 归一化比对**：这两类稿不含 rail（台账 S1），真机内容列 1156dp（横屏）/ 730dp（竖屏）先归一化到 1280 / 854 再比。**注意**：宽度归一化后页面下部会因换行差异纵向错位 ⇒ 分区色差只对**页面上部**有效，下部必须**逐元素**裁切比对（`probe08b.py` 的 `pair()` 就是按「稿 dp 矩形 ×2.5×scale」取真机同一元素）。 |
| `probe08.py` / `probe08b.py` | 栅格取色（遥测条 / 工作区框 / 模型键 / 输入区）+ 逐元素并排 |
| `sheet08.py` | 交付图（三处修复的 稿/改前/改后 并排） |

**审计式判据（本轮定型，可复用）**：判定「某元素该用哪个令牌」时，**跨 8–9 套稿采样同一元素**，
再与各套令牌矩阵比对取「最接近者统计」——单套结论容易被取色噪点或稿的个体差异带偏
（例：F-25 的「＋」圆钮在 9 套里 7 套 ≈ canvas、2 套 ≈ card，**没有一套是 soft** ⇒ 结论稳固）。

## 3. 复现

```powershell
python tools/pass_r2.py 08 r2            # 切主题（语义反查）+ 三视口
python tools/recap_top.py 08 r2fix       # 回顶版
python tools/review_r2.py 08 r2          # R1–R4 复核包
python tools/p3cmp.py 08 r2              # P3 纠对比色
python tools/norm_pair.py 08 engine r2   # engine 归一化比对（+ 分区色差）
python norm_verify.py                    # 本目录：三处修复的逐项取色复验（见 verify 脚本）
python sheet08.py                        # 交付图
```

## 4. 遗留（见交付记录 §5）

① 会话栏分组表头「工作区 · <cwd>」稿中不存在（06/07/08 一致）⇒ **删/留待拍板**；
② **F-24 跨主题影响**：12/17/21 的稿该框并非 paneAlt ⇒ 过这三套时**必须复核**；
③ 非官方主题工具卡「入参」条（需 MCP 端点复现）。
