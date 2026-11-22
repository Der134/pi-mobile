# 平板端全量交付闭环（2026-10-10）— A19 残余收口 + 三处按稿整改 + 功能面零成本回归

> 环境：平板 Xiaomi Pad 7S Pro `02888C1205441540`（2136×3200 @400dpi，横屏 3200×2136，`font_scale=1.0`）。
> 装机：**v1.2.13 / 202（before）→ v1.2.14 / 203（after）**（覆盖安装，数据保留）。
> 用户拍板（本轮开工前）：
> ① 范围 = **C 全量交付闭环**（UI 残余 + 功能面复测 + 重打包覆盖 `releases/` + 十文档同步）；
> ② **有代码改动才升版出包**；③ 花费**限定零成本**（假 key + 设备本地 mock）；
> ④ 三处「实底强调块」按稿改（先议引擎栏徽标 + 22 暗变体 → 再批工具卡徽标）；
> ⑤ 徽标文案**保持「运行中」**，不随稿的「运行时」。
>
> 全轮只有 **1 次意外真实调用**（我自己的探针把 `%2Ftree` 当普通提示词发出，会话 `%2Ftree` 7 条 · `<$0.01`；
> 已删除该会话并如实登记，见 §6）。
> **纪律坑（本轮新增，已回写文档）**：**设置页/子页按 BACK 会直接退出 App**（不是回聊天）⇒ 自动化一律走 rail / `am force-stop` 重启，
> 全程**禁用 BACK**。

---

## 1. A19「逐套过第二轮」四笔残余 —— 结论

| # | 项 | 结论 | 依据 |
|---|---|---|---|
| 1 | **18 aurora** | **已结案（无代码改动）**：rail Δ10 / canvas Δ38 都源自**极光渐变+辉光**（两侧 canvas 中位都不等于 spec 常量）⇒ motif 表现差异，需新增 glow 强度机制才能逼近稿 | `ui-plan-18-2026-10-09/README.md:63-73`（本轮回源复核，未改码） |
| 2 | **19/20「页头底」** | **19 的 Δ40 定性 = `PiMotif.hazard` 顶部警示斜纹带**（`theme_effects.dart:141-146` 只画 `y∈[0,56]dp`），设备上**只在聊天页头透出**（其它栏是不透明面）；稿 4pane 未表现 ⇒ 属 **motif/chrome 差异**，非令牌缺陷。**20 Δ6 在 Δ≤10 容差内** ✓ | 本节 §1.1、`shots/post_L19_fixed_4pane.png`、`crops/p19_top.png` / `p20_top.png`、`a1_analyze.py` |
| 3 | **22 pipog 暗变体** | **全元素比对完成**：rail/pane/页头/输入/引擎栏页头 **Δ0**（v1.1.74 已验的 5 项复现）；**新增发现 3 处不符**（模型键 Δ207 / 次级胶囊 Δ25 / 引擎栏徽标 Δ223）⇒ 已按稿修复（§2） | `a1_analyze.py`、`a8_runs.py`、`v4_verify.py` |
| 4 | **平板主题选择器标定** | 出完整**标定表**（22 卡坐标 + 分段控件），并确认「重开选择器后分段控件 y 恒定（438–478px）」⇒ 旧的「滚动会让分段控件坐标失效」结论**不准确**（真实原因是选中非官方主题时该控件被禁用） | §1.2 |

### 1.1 19/20 页头底（判据：3 框/横带中位 + 众数）

| 套 | 来源 | 3 框中位 | 横带众数（占比） |
|---|---|---|---|
| 19 | 稿 | `#F4F4EE`（= canvas） | `#F4F4EE`×0.484 |
| 19 | 机 | `#E0E0D6`（= paneAlt） | **`#CCCCC7`×0.400** + `#E0E0D6`×0.347（**斜纹带**：亮条纹 = paneAlt、暗条纹 = `#CCCCC7`） |
| 20 | 稿 | `#3A2312` | `#3A2312`×0.495 |
| 20 | 机 | `#352011` | `#341F11`×0.171（Δ6 ≤ 10 ✓） |

⇒ 19 的那一笔不是「取错点」，而是**真实存在的警示斜纹带**；它是主题签名（19 规格 §二「Hazard Stripe 斑马纹」），
但稿的 4pane 没有画。**属「机有/稿无」的 chrome 差异**（台账 §1 口径），不计缺陷。

### 1.2 平板主题选择器标定表（横屏 3200×2136，v1.2.14）

- rail 设置 `(95,772)`；设置导航「外观」箱 `(228,1650,843,1740)`；「选择主题」按钮 `(2829,1374,3105,1494)`；
- 选择器表头关闭 `(2260,289,2380,409)`；**分段控件** 浅色 `(873,438,931,478)` / 深色 `(981,438,1040,478)` / 跟随系统 `(1090,438,1207,478)`
  （= 文本节点；实际点击用 `(900,458)` / `(1032,458)`，与 v1.1.74 记录一致）；
- 卡片区（desc 以两位编号开头）：**第 0 屏** 01–14（两列，行距 230px、左列 x 835–1588 / 右列 x 1613–2365）、
  **第 1 屏**（上滑一屏）15–22，其中 **21 `(835,1831,1588,2036)`、22 `(1613,1831,2365,2036)`**；
- 复现脚本：`tools/r2_themes.py`（`calibrate()` 每次重开选择器逐屏 dump，输出完整表）。

---

## 2. 新发现并修复：三处「实底强调块」+ PiPoG 暗变体单色胶囊（v1.2.14 / 203）

**根因（FACT）**：稿里「π logo / 模型键 / 状态徽标（引擎栏『运行中』、工具卡『执行成功』）」是**同一套实底强调色语义**
（该套 `accent` 实底 + 对比字；官方 PiPoG = 白底黑字），而实现里三处各走各的：模型键 `accent`、
**引擎栏徽标 `okSoft` 淡绿**、**工具卡徽标 `okSoft` 淡绿** ⇒ 「渲染层语义色压过设计稿」同族问题（与 ISSUE-087 同源不同层）。

**证据（稿侧 22 套扫描）**：

| 元素 | 稿 = 该套 `accent`？ | 例外 |
|---|---|---|
| 引擎栏徽标 | **19/22 套命中**（`a9_badge.py`） | 04 `#FFDE59`（套内专色，Δ89）、15 `#606C38`（Δ22）、22 白底（Δ207 vs accent） |
| 工具卡徽标 | **4/4 抽检命中**（19 `#0000FF` / 21 `#D97757` / 06 `#1E88E5` / 01 `#1E56D0`，`crops/toolbadge.png`） | — |
| 模型键 | 21 `#D97757` ✓、19 `#0000FF` ✓、20 `#D4AF37` ✓ | **22 = `#FFFFFF` 白底黑字** |

**设备侧实测（改前 → 改后，P3→sRGB 比色）**：

| 套 | 元素 | 稿 | 改前（v1.2.13） | 改后（v1.2.14） |
|---|---|---|---|---|
| 19 | 引擎栏徽标 | `#0000FF` | `#C3D5BA` Δ213 | **`#0000FF` Δ0** |
| 20 | 引擎栏徽标 | `#D2AE37` | `#464D31` Δ140 | **`#CFAB37` Δ3** |
| 21 | 引擎栏徽标 | `#D97757` | `#DEE2D6` Δ127 | **`#D97757` Δ0** |
| 22 | 引擎栏徽标 | `#FEFEFE` | `#1F3D32` Δ223 | **`#FCFCFC` Δ2** |
| 22 | 模型键 | `#FFFFFF` | `#2FB582` Δ207 | **`#FFFFFF` Δ0** |
| 22 | 思考键 / 3 个指标胶囊 | `#383838` | `#1F312C` Δ25 | **`#383838` Δ0** |
| 21 | 模型键/思考键/指标胶囊 | `#D97757`/`#F6E9E2`/`#F6E9E2` | 同 | **Δ0/Δ0/Δ0（无回归）** |
| 19 | 模型键/思考键/指标胶囊 | `#0000FF`/`#E8E8FF`/`#E8E8FF` | 同 | **Δ0/Δ0/Δ0** |
| 20 | 上述四项 | — | — | **Δ1/Δ5/Δ7/Δ3** |
| 21 | 工具卡「执行成功」徽标 | ≈`#D97757` | `okSoft` 淡绿 | **`#D97757`（宽 115dp）Δ0** |

**实现（最小改动，4 处 + 1 个 getter）**：

| 文件 | 改动 |
|---|---|
| `app/lib/ui/tokens.dart` | `brandBg/brandFg` 注释扩为「π logo / 模型键 / 状态徽标」三使用点；新增 `chipBg`（`pipog && dark` ⇒ `#383838`，否则 `accentSoft`） |
| `app/lib/ui/engine_page.dart:1148-1161` | 引擎栏徽标 `okSoft/ok` → `brandBg/brandFg` |
| `app/lib/ui/chat.dart:729` | 工具卡成功徽标 `ok/okSoft` → `brandFg/brandBg`（失败态 `errText/errBg` **不动**） |
| `app/lib/ui/chat.dart:1136-1162,1244-1262` | 模型键 `accent/btnText` → `brandBg/brandFg`；思考键 + 3 指标胶囊 `accentSoft` → `chipBg` |
| `app/test/logic/tool_error_badge_test.dart` | 契约断言随规则更新（成功徽标 = `brandBg/brandFg`，仍要求失败分支在前） |

**取值不变量**：非 pipog 主题 `brandBg == accent`、`brandFg == btnText`、`chipBg == accentSoft` ⇒ **其余 20 套取值逐字节不变**
（19/20/21 三套 Δ0/Δ1–7 实证无回归）。

---

## 3. 闸门与交付

```
dart analyze            → No issues found!          ✅
逻辑测试                → 33/33 全部通过            ✅（含契约测试更新后复跑）
构建（镜像目录/前台）   → √ Built …app-release.apk (68.9MB)  EXIT=0  ✅
产物 v1.2.14 / 203      → pipocket-v1.2.14-arm64-release.apk
                         72,292,558 B
                         sha256 55278AE7E89419C45B0E8CA112C03465B876199427CA4B6BD395AB0FCADCBA75
复核（AGENTS §5.2）     → 双次读取一致 ✓ / zipfile.testzip()=None ✓ / 与**构建镜像**一致 ✓
                         / 与**设备拉回 base.apk** 一致 ✓（三处同一哈希）
装机                    → 平板 versionName=1.2.14 ✅（覆盖安装，数据保留）
```

---

## 4. 平板功能面零成本回归（v1.2.14；无真实调用）

| 项 | 结果 | 证据 |
|---|---|---|
| 引擎启动 / 就绪 | `引擎就绪：deepseek-v4-pro · off`、运行卡/KPI 全渲染 | `op3_02_import_mcp.png`、`post_toolcard_21b.png` |
| `/tree`（空会话） | 只读概览正常（条目 2 / 端点 1 / 分叉点 0 / 当前分支 2） | `op3_01_tree_empty.png` |
| `/import`（MCP 工具卡 fixture） | **已导入并切换** + **跨工作区同步**（`/storage/emulated/0/Download`）+ 落位到 `--storage-emulated-0-Download--/` | `op3_02_import_mcp.png` |
| `/import`（图片 fixture） | 同上（会话 `01a12148-…`）；**F5 图片渲染目视确认**：`read` 工具卡 → 图片块（蓝底 `F5 IMAGE`）+ caption `图片 · image/png · 约 1.6 KB（点图放大）` + 输出 `MOCK_F5_TOOL_DONE` | `op3_04_import_image.png`、`op13_02_scroll2.png` |
| `/tree`（导入后） | 多条目概览正常 | `op3_03_tree_after.png` |
| 工具卡渲染 | `⚡ MCP · mcp__mcpmock__echo_text` + **入参条** `{ "text": "A12PROBE" }` + 输出 + 展开 | 同上 |
| 工具卡失败态 | `执行失败 · 0.0s ✗`（红）仍在（ISSUE-087 不回归） | `ws1_hi.png` |
| ISSUE-090 统计条 | 实时 `1 轮 · 3 步 · — · 4 tok · 缓存命中 0.0%`；历史 `4 轮 · 52 步 · 1.6M tok · 95.2%` | `op3_02_import_mcp.png`、`ws1_hi.png` |
| 会话七项操作菜单 | 长按会话卡 → **继续此会话 / 重命名 / 克隆 / 分叉 / 导出 HTML / 删除会话** 六项齐全（导出按钮在引擎栏） | `op10_02_sessions_after.png` |
| 删除会话 | 本轮 3 个探针会话**逐个删除成功**（长按 → 删除会话 → 确认） | `op11_01_sessions_clean.png` |
| 导出 HTML | 引擎栏按钮可点（回执为 snackbar，未截图捕获） | `op3_05_export_html.png` |
| MCP 组页 / hub | 组页渲染 ✓；点组卡进入 **MCP 服务器管理** hub（`添加 Server` + 空态说明 + CLI 输出区）✓ | `op6_10_mcp_group.png`、`op9_10_mcp_hub.png` |
| B15 compact 诊断开关 | 开关存在且**读写可用**：`false → true → false`（拨后复读 checked 变化），已还原为出厂默认 **关** | `op8_01_diag_on.png`、`op8_02_diag_off.png` |
| 资源页（F4） | 技能/提示模板/主题三节 + 空态 + 刷新（命令表 2 条） | `w3_land_resources.png`、`w3_port_resources.png` |
| 设置页六组 | 压缩与重试 / MCP 协议生态 / 扩展与技能 / 供应商凭证 / 外观 / 关于 全部渲染 | `w2_*_set_*.png` |

---

## 5. 整页走查（UI 冻结判据 3：非白比 > 0，防整页空白）

| 视口 | 引擎 | 会话 | 聊天 | 设置 | 设置子页 | 资源页 |
|---|---|---|---|---|---|---|
| 横屏 | 0.3577 | 0.1622 | 0.3364 | 0.3064 | 0.2558–0.3558 | 0.0971 |
| 竖屏 | 0.3509 | 0.1607 | 0.1204 | 0.3678 | 0.3431–0.4147 | 0.0732 |

**12 页 × 2 视口 = 24 张全部 > 0**，无整页空白（证据 `shots/w2_*.png`、`w3_*.png`）。

---

## 6. 方法学坑（本轮新增，已回写 LESSONS/TROUBLESHOOTING）

1. **设置页/子页按 BACK 会退出 App**（不是回聊天）：`pi.sh('input','keyevent','4')` 会让应用退到桌面，
   后续截图全成**桌面**（首次误判为「主题选择器把设备转成竖屏」）。⇒ 自动化**禁用 BACK**，改 rail 切换或 `am force-stop` + 重新拉起。
2. **竖屏截断误判**：`pi.rotate('landscape')` 后用 `am force-stop` 重启，App 会按**当前物理方向**重建 ⇒ 需在使用前重新确认截图尺寸。
3. **`pi.sh()` 会给参数加 `shell` 前缀** ⇒ `push`/`pull` 等 adb 子命令必须直接调 adb；本轮首次 fixture 推送**静默失败**（`/import` 报文件不存在）。
4. **composer 不在 uiautomator 语义树里**（dump 里查不到「输入消息」）⇒ 输入框聚焦必须用**标定坐标**
   （横屏 `(1735,1970)`、竖屏 `(1163,3017)`）；`adb shell input text` 里空格写 `%s`，`/` 可直接输入。
5. **设置页开关不能按「含关键字的最小节点」定位**：容器节点会吞并整张卡的文字 ⇒ 取到错误行的开关（本轮一度把**自动压缩**误拨为 OFF，已还原）。
   正确做法 = 先列出卡内全部点击开关（`x>1700`、尺寸 < 200×200）并按 y 排序，逐个核对 `checked`。
6. **一处意外真实调用（如实登记）**：探针里写成 `input text '%2Ftree'`（缺 `/`）⇒ App 按普通提示词**真的发给了模型**，
   产生会话 `%2Ftree`（7 条 · `<$0.01`）。已删除该会话；此后所有输入均先用正斜杠。

---

## 7. 未验证 / 残留（不写成 PASS）

1. **MCP「新增/删除 Server」UI 本轮未重跑**（需向用户 `pihome/mcp.json` 写条目；沿用「不碰用户配置」纪律，只做到 hub 页可进入 + 空态正确）。
   上次真机 PASS 记录 = v1.1.12 §3.2；机制（直读写 `mcp.json`）验证 = v1.2.1。
2. ~~**引擎栏「工作区」卡在跨工作区操作后不刷新**~~ ⇒ ✅ **已修（2026-10-10 第二轮，v1.2.15 / 204）**，见 §10。
3. ~~**切换会话不会同步工作区**~~ ⇒ ✅ **已拍板并落地**（用户：「切换会话应同步工作区」），见 §10。
4. **导出 HTML 回执**只有截图，未捕获 snackbar 文本；**重命名/克隆/分叉**只验证了菜单项存在（未逐项跑到底）。
5. **04 / 15 两套的引擎栏徽标**按稿仍是套内专色（`#FFDE59` / `#606C38`），本轮统一到 `accent` 后残差 Δ89 / Δ22 —— 属**套级专色**，未新增机制。
6. **18 aurora 的 glow/motif 强度机制**（要逼近稿需新增参数）—— 未做，需拍板。
7. **22 亮变体无稿**：本次改动使 pipog 亮变体的模型键也变白底黑字（与 `brandBg` 定义一致）；亮变体无设计稿 ⇒ 只能标注「与既有官方白底黑字语义一致」，不计 PASS。

## 8. 设备还原（FACT）

- 3 个探针会话（`call the echo tool` / `read /sdcard/Download/f5pic.png and describe it` / `%2Ftree`）**已删除**，复检 0 命中；
- `/sdcard/Download/closeout_{mcp,img}.jsonl` **已删**（复检 `closeout` 计数 0）；
- 工作区 `/cd` 切回 **`/storage/emulated/0/pi agent/default`**（复检回执 + 页头）；
- 主题 = **21 PiPoC 暖白典雅**（复检设置页字段）；`font_scale = 1.0`；
- 自动压缩 = **ON**、自动重试 = **ON**、compact 诊断帧 = **OFF**（出厂默认，逐项复读 `checked`）；
- 自动旋转已恢复（`accelerometer_rotation=1` / `user_rotation=0`）。

## 9. 目录内容

`tools/`：`tp.py`（本轮 adb/截图/采样封装）、`r1_calib.py`、`r2_themes.py`（选择器标定 + 逐套抓图）、
`r4_capture.py`、`a1_analyze.py`/`a4_chip.py`/`a5_chiphist.py`/`a7_elements.py`/`a8_runs.py`/`a9_badge.py`/`a10_devbadge.py`/`a11_toolbadge.py`（稿机比色）、
`v1_capture.py`/`v4_verify.py`（修复后复验）、`w2_walkthrough.py`/`w3_resources.py`（整页走查）、
`op2..op18_*.py`（功能面回归、设备还原、ISSUE-092 A/B）、`ws1/ws2`（工作区链路探针）。
`shots/`：本轮全部截图与 dump（`post_*` = 修复后；`w2_*`/`w3_*` = 走查；`op*`/`ws*` = 功能回归）。
`crops/`：稿/机并排裁图（`p19_top` / `p20_top` / `p22_chip` / `p21_chip` / `enghead2{1,2}` / `badges4` / `toolbadge`）。
`REPORT.txt` / `op*.log` / `ws*.log`：脚本原始输出；`logic-tests2.log`：33/33、`logic-tests3.log`：34/34；`device-base.apk`：设备拉回产物（哈希核对用，可删）。

---

## 10. 第二轮（同日）：ISSUE-092 修复 —— **切换会话即同步工作区**（v1.2.15 / 204）

**用户拍板**：「解决现有，问题切换会话应同步工作区」⇒ B 选 (a)，并一并修 A（卡片刷新）。

**问题（FACT，见 §7.2/§7.3）**：① 跨工作区操作后引擎栏「工作区」卡保留启动时旧值（重启才正确）；
② `sessions_page._continue → switchSession` 只发 RPC、不同步工作区，而 pi 的 `switch_session` 采用**目标会话头行 `cwd`** 重建 runtime。

**修复（4 文件，最小改动）**：

| 文件 | 改动 |
|---|---|
| `app/lib/session_files.dart` | 新增**纯函数** `workspaceToSync(headerCwd, currentPath)`：缺失/全空白/与当前逐字相同 ⇒ `null`（不动） |
| `app/lib/session_manager.dart` | `switchSession()` 在**成功位校验后、`sessionChanged++` 前**调 `_syncWorkspaceForSession(path)`：读目标会话头行 cwd → 按上述判据写 `WorkspaceManager.setCurrentPath` + `EngineService.cwdOverride` + `_enteredPath` |
| `app/lib/session_manager.dart` | `importSessionFile` 回执判据改用**切换前**的工作区（否则「（已同步）」永远不显示）+ 一次幂等兜底 |
| `app/lib/ui/engine_page.dart` | `attach/detach` 订阅/退订 `sessionChanged`；新增 `refreshWorkspace()`（只重取工作区 + 该工作区会话数），`refresh()` 复用它 |

**闸门**：`dart analyze` 0 / 逻辑测试 **34/34**（新增 `session_workspace_sync_test`：9 条纯函数 + 23 条接线契约，`logic-tests3.log`）/
单包构建 `√ Built 68.9MB` / 产物三处同哈希 `383DBD30…0F84` / 装机 1.2.15。

**真机 A/B（FACT，零成本；`op18_ws_sync.py`，每阶段断言方向 + 归一化末两段）**：

| 步骤 | 页头（`cwdOverride`） | 引擎卡（`currentPath`） | 结果 |
|---|---|---|---|
| ① `/cd` → `pi agent/default` | `pi agent/default` | `pi agent/default` | ✅ PASS |
| ② `/cd` → `Download` | `0/Download` | `0/Download` | ✅ PASS |
| ③ **工作区 = Download 时切到 `pi agent/default` 组会话 `hi`** | **`pi agent/default`** | **`pi agent/default`** | ✅ **PASS（修复判据）** |
| ④ 收尾 `/cd` → `pi agent/default` | `pi agent/default` | `pi agent/default` | ✅ PASS |

反向方向（切到 Download 组会话 ⇒ 两处同变 `0/Download`）见 `shots/op17_02_switch_to_download.png`；
目视：`shots/op15_03_switch_to_default.png`（v1.2.15，页头 `hi …/pi agent/default` + 引擎卡同值）。

**方法学（本轮新增，已回写 LESSONS L44）**：三次 FAIL 全是**度量**问题 —— ① 页头是 `…/尾两段` **短路径**（`shortCwd`），
正则只认全路径 ⇒ 取不到；② 引擎卡文本尾部带 ` GUI 与 /cd 共用…` 后缀 ⇒ 需按 ` GUI` 截断；
③ `am force-stop` 后方向按**物理姿态**重建 ⇒ 强制横屏失效（且静默）⇒ 每阶段先断言尺寸。判据归一化为**末两段**后四阶段全 PASS。

**残余（未计 PASS）**：引擎**进程实际 cwd** 无零成本回读手段；`renameSession` 跨工作区瞬时双切未取样；手机侧未装机。

**交付记录**：`pipocket/releases/VERSIONS-v1.2.15.md`；实现提交 `2d1dc6a`。

