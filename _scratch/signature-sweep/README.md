# signature-sweep — 18 种主题签名形态真机扫描（2026-10-08）

> 目的：把 `ui/theme_signature.dart` 的 **18 种签名形态**逐套真机渲染确认（此前只验了 4 种）。
> 设备：手机 OPPO PMA110 `3B1647011PA00000`（1440×3168）+ 平板 Xiaomi Pad 7S Pro `02888C1205441540`。
> 版本：**v1.1.16 / 128**（pipoc）。截图内容 = 引擎页首屏的签名 KPI 条区域。
> 纪律：本目录只增不删；结论外迁 `pipocket/docs/acceptance.md` §17、`pipocket/docs/progress.md` phase-92。

## 结论：18 / 18 形态真机 PASS

| 形态 | 主题 | 真机表现（本次截图） | 证据 |
|---|---|---|---|
| bento | 01 便当盒网格 | 非对称四格（pi 版本/工具/会话/MCP，含副行） | `../design-gap-2026-10-08/10_crop.png` |
| swiss | 02 瑞士极简 | `TOOLS 8 / NODE / SESSIONS`，**0 圆角 + 细描边 + 网格底** | `phone_sweep_1.png` |
| glass | 03 毛玻璃拟态 | 半透圆角模块 + 柔和渐变底 | `phone_sweep_1.png` |
| brutal | 04 新野兽派 / 19 粗野主义 | **粗黑描边 + 硬偏移黑投影** | `phone_sweep_1.png` |
| giant | 05 夸张极简 | 超大字号 `8` + 单点品红 | `phone_sweep_1.png` |
| flat | 06 现代纯平 | 纯色块零投影 | `phone_sweep_1.png` |
| elev | 07 多维分层 | 多层环境光软阴影 | `phone_sweep_2.png` |
| soft | 08 新拟态 / 15 有机 | 双向微阴影枕垫块 | `phone_sweep_2.png` |
| oled | 09 纯黑 OLED | 真黑 + **磷光绿等宽读数** | `phone_sweep_2.png` |
| hero | 10 主角中心 / 18 极光 | **渐变 Hero 卡**（`HERO RUNTIME` + 引擎状态 + pi/Node） | `phone_sweep.png` |
| glossy | 11 功能矩阵 | 全圆角**光泽药丸**模块 | `phone_sweep_2.png` |
| chapter | 12 叙事驱动 / 21 PiPoC | `CHAPTER 01 · RUNTIME` 章节标头 | `../phone-2026-10-08/11_crop.png`、`restore_phone_crop.png` |
| kpi | 13 高管驾驶舱 | KPI 大数 + **`GROW` 决策标签** | `phone_sweep.png` |
| dense | 14 数据高密 | 等宽性能矩阵 `PI/NODE/TOOLS/MCP` | `phone_sweep.png` |
| memphis | 16 孟菲斯 | **贴纸模块 + 斜纹底 + 2×2 非对称** | `phone_sweep_2.png` |
| win95 | 17 蒸汽波 | **Win95 渐变标题栏** `[_][□][✕]` + 等宽读数 | `../design-gap-2026-10-08/sig_combo.png` |
| vu | 20 拟物硬件 | **黄铜 VU 表头**（自定义 painter 指针） | `../design-gap-2026-10-08/sig_combo.png` |
| mono | 22 PiPoG | 单色行 + **翠绿点** | `phone_sweep.png` |

拼图清单：`phone_sweep.png`（02/10/13/14/22）、`phone_sweep_1.png`（02/03/04/05/06）、`phone_sweep_2.png`（07/08/09/11/16）、
`../design-gap-2026-10-08/sig_combo.png`（01/17/20）。全部**逐张复核**。

## 过程记录（坐标标定，供复用）

- 手机主题选择器为 **2 列网格**：未滚动时 01–12 可见（行距 ≈ 328px，列 x ≈ 376 / 1058，首行 y ≈ 1074）；
  一次 1500px 上滑后 11–22 可见（13 = (376,1224)、14 = (1058,1224)、22 = (1058,2780)）。
- 手机设置左导航：`外观` ≈ (260, 2329)；「选择主题」按钮 ≈ (1060, 900)；选择器关闭 `✕` ≈ (1312, 530)。
- **平板坐标漂移（重要经验）**：新增「MCP 协议生态」导航项后，**设置左导航列从 x≈300 移到 x≈500–900**，
  旧坐标 (304,·) 落在 rail 与导航列之间的空白 ⇒ 第一轮平板扫描 22 次点击全部落空（截到设置页而非引擎页），
  改用手机后一轮跑通。**导航项增删后必须重新标定坐标。**
- 平板标定结果（task v1.1.16）：
  - rail（最左窄栏，x ≈ 80）：`引擎 ≈ 270–330`、`会话 ≈ 370–450`、`聊天 ≈ 460–540`、`设置 ≈ 550–640`
    ——注意 rail 的纵向位置会随所在页面/状态略有差异，点按前**先截图确认高亮项**。
  - 主题选择器（平板）：滚动到底后 `21 PiPoC ≈ (1218,1838)`（行距 ≈ 210px，两列 x ≈ 1218 / 1982）；
    关闭 `✕ ≈ (2326,266)`；「选择主题」按钮 ≈ (2972,1366)。
- **装置状态已恢复**：平板回到 **21 PiPoC**（`t_theme_check_crop.png`：引擎页 `CHAPTER 01 · RUNTIME` 条 + PiPoC 暖白），
  手机同样为 **21 PiPoC**（`restore_phone_crop.png`）。

## 遗留

- `00-MASTER-INDEX` §3 的 220 张渲染图仍只走查 **bento 全套 10/10 + 13/17 四栏抽样**；
  结构同构已证明，剩余为逐套 chrome 核对（登记 TODO A13 第三期）。
- OAuth 真实端点未联调（离线无 OAuth MCP）。
- 平板 `t_picker_bottom.png` / `t_after_pick.png` 记录了一次失败的重试（选择器二次打开后的滚动态），
  可作为「选择器滚动态会变、坐标不可跨状态复用」的实证。
