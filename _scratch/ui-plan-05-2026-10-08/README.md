# 05 夸张极简 · 巨型 RPC 值「字体扁」修正（F-17）— 证据包

> 用户指令（2026-10-08）：「把 UI 方案实现的第五个的问题解决，目前 RPC 延迟栏目的数字 `0.56 ms` 字体还是扁的」。
> 交付版本：**v1.1.59 / 171**（双 flavor）；交付记录 `pipocket/releases/VERSIONS-v1.1.59.md`；
> 台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §F-12 / **§F-17**。
> 本目录只增不删；PNG 不入库（与 `_scratch` 既有口径一致），`.py` 脚本入库以便复现。

## 1. 结论（一句话）

巨型值原来走 `piTitle` ⇒ 05 的 titleFont = **Syne**（`fontWeight: w800` → **ExtraBold**），数字/小写**超宽**
（宽高比 1.32–1.79，是官方稿 0.61–0.72 的 ≈2.5 倍）；且稿的 `ms` 是**小号单位**（x 高 = 数字高 ×0.389），
实现里与数字同号。改为 **Inter w800 数字 + ×0.53 小号单位**（`Text.rich`，两段自然基线对齐）。

## 2. 尺子（为什么定量可比）

| 事实 | 值 | 来源 |
|---|---|---|
| 平板物理分辨率 | 3200 × 2136 | `adb shell wm size` |
| 密度 | 400（DPR **2.5**） | `adb shell wm density` |
| ⇒ 逻辑视口 | **1280 × 854** | 3200/2.5 × 2136/2.5 |
| 官方稿 canvas | **1280 × 854** | `UI-Design-Gemini/renders/exaggerated_tablet_wide_engine.png` |
| ⇒ 结论 | **1 稿像素 = 1dp**；真机截图像素 ÷ 2.5 = dp | 本目录 `final_verify.py` |
| 比对基线 | `font_scale = 1.0`（出厂 1.25 会制造假缺陷） | `adb shell settings get system font_system`→1.0 |

## 3. 定量结果（真机像素，DPR 2.5）

| 量 | 稿 | 改前 v1.1.58 | 改后 v1.1.59 |
|---|---|---|---|
| 数字宽高比（0/5/6 或 3/0/2） | 0.61–0.72 | **1.32–1.79** | **0.75–0.83** |
| 数字高度 | 18dp（=45px） | 34 / 43 / 44px（**不等高**） | **47px 一律等高**（=18.8dp） |
| 单位 `ms` | x 高 7dp、宽 16dp（小号字尾） | 与数字同号：`m` = 101×33px，`ms` = 154px | x 高 19px、`ms` ≈48px |
| 单位 x 高 / 数字高 | **0.389** | 0.62 | **0.404** |

- 改前（设置页宽卡 26dp）：`shot_00_now.png` — `0.56ms`
- 改后（设置页宽卡 26dp）：`shot_03_v1159_settings.png` — `302ms`
- 改后（引擎栏窄槽 16dp）：`shot_01_v1159_engine.png` — `826ms`
- **三方并排**：`FINAL-before-after.png`（稿 ×2.5 / 改前 / 改后）

## 4. 复现步骤

```powershell
# 0. 基线钉死
adb shell settings get system font_scale        # 必须 1.0
adb shell wm size ; adb shell wm density        # 3200x2136 / 400
# 1. 抓图（必须先写设备端再 pull，PowerShell 重定向会损坏 PNG）
adb exec-out screencap -p > shot.png
# 2. 定量（逐字形 ink 宽高比；先定位卡片边框，再量内部文字）
python final_verify.py
python glyph_ratio.py     # 候选字体逐字形宽高比 vs 稿
python axis_check.py      # 真机实际渲染字重的反查（Syne w400=115 / w800=225 / 真机=219）
```

## 5. 脚本清单

| 脚本 | 作用 |
|---|---|
| `crop_cmp.py` | 稿 vs 真机 巨型值裁剪 + ink 宽高比 |
| `ratio_probe.py` / `glyph_ratio.py` | 候选字体（含各 VF）逐字形宽高比标定 |
| `font_probe.py` / `syne_weight_cmp`（见 `weight_and_face.py`） | 判定真机字体 = **Syne w800**（剪影比对） |
| `axis_check.py` | 真机字重反查（ink 宽度 vs 各权重本地渲染） |
| `sim_fix.py` / `sim_fix_v2.py` | 修复方案的**离屏仿真**（改码前先验证参数） |
| `dev_value_measure.py` / `card_ink.py` / `final_verify.py` | 真机逐字形 ink 量测 |
| `weight_and_face.py` / `inter_weight_check.py` | 字重/字族对照图与轴序坑复现 |

## 6. 工具坑（已写入 [LESSONS.md](../../LESSONS.md) L26 与 [MEMORY.md](../../MEMORY.md)）

`Inter-VF.ttf` 有**两根轴**（`Optical size`, `Weight`）：PIL `set_variation_by_axes([800])` 会把 800 写进
**第一根轴**（opsz）而 Weight 仍是 400 ⇒ 首轮「候选字体标定」量到的其实是 w400。**多轴 VF 必须按轴序传**
（`font.get_variation_axes()` 先打印）。
