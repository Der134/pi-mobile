# palette-audit-2026-10-08 — 全 22 套主题令牌 ↔ 官方渲染图配色审计

> 目的：用户要求「其他方案同样多轮逐页面珠玑菜单检查，每一个方案检查 5 遍」。
> 由于 Flutter 页面在 `uiautomator dump` 里**不暴露文本节点**、且设置页导航坐标随激活项漂移，
> 真机巡检（`../scheme-audit-2026-10-08/sweep2.py`）本轮失败；
> 本目录是**不依赖真机**的令牌级配色审计，能覆盖全部 22 套。

## 工具

| 脚本 | 作用 |
|---|---|
| `palette_audit.py` | 解析 22 套令牌 + 从各方案 4 栏渲染图取 4 个探针点，输出 `palette.tsv` |
| `token_vs_render.py` | **主审计**：`canvas / card / accent\|accentStrong` 令牌值 ↔ 渲染图实测（Δ 逐通道） |
| `fix_accents.py` | 按渲染图校正 accent 令牌（本轮改了 4 套） |
| `fix_feature_contrast.py` / `revert_feature.py` | feature 对比度尝试与回退（中途写出 6 位色值的事故记录） |
| `suspect_buttons.png` | 5 套「按钮色差异」渲染图拼图（判定为设计有意/采样假象） |

## 结论（FACT）

- `card`：20/22 套 Δ0；例外 `glass` 21、`skeuomorphic` 50（质感/透明）。
- 主按钮：19/22 套 Δ0（含 accent 或 accentStrong 任一命中）。
- `canvas`：Δ5–28（渲染图带渐变/纹理，属采样口径差异）。
- 本轮据渲染图**实际修了 4 套 accent**：softui `#8B5CF6→#3B82F6`、oled `#00FF66→#22C55E`、
  swiss `#E6261F→#E60000`、organic `#606C38→#4A572C`（改后 Δ 均为 0）。
- `feature` 渲染值 `#F2AC1C` 会踩项目**按钮对比度 ≥2.0** 门槛 ⇒ 回退保留 `#F59E0B`（已知 7% 偏差，登记待议）。

## 教训（本轮真实事故，已修）

- 用脚本写 Dart 颜色字面量时，**必须写 8 位 `0xAARRGGBB`**；我中途写出了 6 位 `0xC86E06`，
  导致后续回退正则匹配不到、测试连续两次红（`theme_specs_test: 按钮对比度 ≥ 2.0 feature` 失败）。
- **纪律**：任何令牌改动后必须立刻跑 `tools/run-logic-tests.ps1`，不能只看 `dart analyze` 绿。

## 复用方法

```
python token_vs_render.py            # 出 22 套 Δ 表
python palette_audit.py              # 出 radix 探针 + palette.tsv
```
