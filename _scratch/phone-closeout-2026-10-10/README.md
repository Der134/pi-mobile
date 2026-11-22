# 手机侧 TODO 收尾轮 — 证据总报告（2026-10-11，OPPO PMA110）

> **范围（ASSUMPTION 假设）**：根 [TODO.md](../../TODO.md) 中全部「手机侧」开放项 —— A11 残余、A13③、A17 残余、A8 残余、B7、B8、A21 残余、§7（F1–F6 手机侧装机冒烟）。
> **设备（FACT）**：OPPO PMA110 `3B1647011PA00000`，Android 16，1440×3168，`font_scale=1.0`；adb `D:\Android\sdk\platform-tools\adb.exe`。
> **版本（FACT）**：v1.2.36 / 225（assetVersion 7 / pi 1.0.4 / node 26.4.0）。
> **素材来源（FACT）**：22×7 主题 sweep、B7 首轮、B8 首跑的原始素材由**上一轮会话**（2026-10-10 23:40 → 10-11 04:25）采集；
> 本轮（2026-10-11 04:26 起）独立复核关键锚点（三重哈希 / 色域锚点 / 主题身份色 / COMPARE 幂等重跑），并补完
> B7 判据④、B8、A8、§7 冒烟、设备还原与全部文档回填。

---

## 0. 结果速览（FACT）

| 项 | 结果 | 关键证据 |
|---|---|---|
| 交付物一致性 | ✅ releases = 设备拉回 = 构建镜像，三处同哈希 `7CA6D310…F57EB200`（72,330,910 B） | §1 |
| A11 残余（升级 + 冒烟） | ✅ 手机运行 v1.2.36；5 页冒烟非白 0.1773–0.3483；关于卡逐字 `PiPocket v1.2.36 (225)` | §2 |
| A13③（7 视图 × 22 套） | ✅ 154 张设备截图 + `COMPARE.md` 154 行；身份色正确管线复核 22/22 Δ0（vaporwave pane Δ4） | §3 |
| A17 残余（MCP hub 对稿） | ✅ 标题 `MCP 服务器管理` + 右上 `添加 Server`，与稿一致 | §4 |
| B7（手机失败态） | ✅ 判据①②③ PASS；判据④ = 横屏面板**无该展示面**（6 dump + 5 次面板内滚动为证） | §5 |
| B8（ISSUE-065/066） | ⚠️ ISSUE-066 helper **PASS**；ISSUE-065 清除语义/停引擎清空 = **阻塞于新立项 ISSUE-098**（pi 1.0.4 资产缺 jiti，扩展一加载引擎就崩） | §6 |
| A8 残余（SAF 手机 E2E） | ⚠️ **明确放弃自动化**（三重依据）；人工 30 秒路径保留 | §7 |
| §7 手机侧装机冒烟 | ✅ F1/F3/F4/F5/F6 逐项取证；F2 由 22 套 sweep 的 hub/drawer 取证；A9/B16 开关 PASS；ISSUE-092 同步在 `/import` 复现 | §8 |
| 设备还原 | ✅ 主题 21（canvas Δ0）、工作区 `pi agent/workspace`、扩展 0 项、代理空、探针会话/夹具已删、旋转/息屏复原 | §10 |

---

## 1. 前置与哈希核对（FACT）

- 设备 `dumpsys package com.pipocket.pipoc`：`versionName=1.2.36` / `versionCode=225` / `lastUpdateTime=2026-10-10 23:40:05`（覆盖安装，数据保留）。
- sha256 三处一致（本会话用 Python hashlib 逐字节复算）：
  ```
  pipocket/releases/pipocket-v1.2.36-arm64-release.apk  = 7CA6D310…F57EB200  72,330,910 B
  _scratch/phone-closeout-2026-10-10/device_base.apk    = 同
  F:\workspace\pipocket-rel-build\app\build\...\app-release.apk = 同
  ```
- **色域事实（FACT，本轮独立复核）**：手机 `screencap` 是 **sRGB** —— PNG 带 `srgb` 标记；
  锚点 `sweep/01/phone_portrait_mcp_oauth.png(500,1076)=#1E56D0`（spec accent）与
  `sweep/20/phone_portrait_chat.png(928,288)=#D4AF37`（spec accent）均 **Δ0**。
  ⇒ 手机比色**禁止**套用平板的 P3→sRGB 管线（会制造假差异）；稿直读 + 真机直读。
  （对照：平板 Xiaomi 是 Display-P3，见 MEMORY「验证环境事实」。）

## 2. A11 残余 —— 覆盖安装 + 冒烟（FACT）

- `smoke/`：chat/引擎/会话/设置 四页 + `05_settings_about.png`；非白比 0.1773 / 0.3483 / 0.2852 / 0.2092；
  about 卡肉眼逐字 `PiPocket v1.2.36 (225) · pi 1.0.4 · node 26.4.0（内嵌）`、App 主题 = PiPoC 暖白典雅。
- 累积改动中可零成本复测的功能点（本轮新增）：
  - **A9** 会话列表「只看当前工作区」：点开 ⇒ `当前工作区 8/8` + 组说明；再点还原（截图 `s1/s1_a9_on.png`）。
  - **B16** `compact 诊断帧（diagCompactFrames）` 开关：`checked false→true→false`（复读还原）。
  - **B4/093/094/095/096/097/A3 停止键**：本轮未逐项在手机上重跑——属「代码共享 + 平板 v1.2.16→24 已验」，
    手机仅做了整体冒烟与上表功能点（如实登记，见 §11）。

## 3. A13③ —— 手机 7 视图 × 22 套（FACT + 定性）

- `sweep/01..22/`：每套 7 张（chat / engine / settings / mcp_hub / mcp_drawer / mcp_oauth / landscape），
  共 **154 张**，全部带 `status.json`（含主题选中复核 Δ0–3）。
- `COMPARE.md`：154 行逐张「主色覆盖率 + 稿前 3 主色 + canvas/pane/accent 命中 + 非白比」；`compare.py` 幂等重跑一致。
- **身份色正确管线复核（本轮，`IDENTITY-RECHECK.md`）**：22 套直读最佳族 **全部 canvas Δ0**（17 vaporwave pane Δ4；
  20 skeuo soft→canvas 差异属采样口径，Δ仍 ≤4）⇒ 主题身份成立。
  ⚠️ 备注：`sweep.py:verify_theme()` 曾对 sRGB 图套 `to_srgb()`（管线误用），因探针是近中性色故 Δ 仅 0–3；
  本轮已用正确管线复算，结论不变。
- **低覆盖率定性（INFERENCE，待后续深化）**：glass 38.6% / vaporwave 56.0% / aurora 85.5% / skeuo 87.8%。
  这些套的稿面是**渐变/mesh/纹理**（大面积连续色），而「主色覆盖率」只问「稿的前 8 主色是否能在真机图中找到 Δ≤10」——
  渐变中间色的连续谱与实现层（flat token + motif 绘制）本就不逐像素等价；与平板侧已接受的
  「motif/glow 增量近似」同源（v1.2.28 / 18 号结论）。不计缺陷，标注为**表现层差异**。
- `21 pipoc hub accent ✗`（6/7）：hub 当前为空态（未配置服务器），页面无 accent 元素；不计缺陷。

## 4. A17 残余 —— MCP hub 对稿（FACT）

- `cal/calh_hub.png` + `shots/calh_hub.xml`：hub 标题 = **`MCP 服务器管理`**（稿同名字面），右上按钮 = **`添加 Server`**
  （另有 `刷新`/`Back`）。稿 `pipoc_phone_portrait_mcp_hub.png` 的「标题 + 右上添加 Server」结构对上 ⇒ A17 残余收口。

## 5. B7 —— 手机失败态复测（FACT）

- 样本：黑洞代理 `http://127.0.0.1:9`（零计费）→ 重启引擎 → 连通性自检失败。
- 判据：① 竖屏 hero `自检失败：网络不可达或超时…（原始错误：Connection error.）` = **True**；
  ② 横屏 hero 仍为失败文案（不被 SP 旧成功串覆盖）= **True**；
  ③ 竖屏团队面板「自检与安全探针」行 = 失败文案、无旧 `上次自检 ✓` = **True**；
  ④ 横屏团队面板 = **该行不渲染**：6 次 dump + 5 次面板内滚动（内容逐字不变：仅 `Dismiss`/团队标题/2 张成员卡），
  ⇒ 该展示面在横屏不存在；横屏同源可见面 = 引擎 hero（判据②）。ISSUE-072 的原始展示面（聊天页统计条）已由
  ISSUE-090 会话统计条替代（实测随会话更新，非自检回执）⇒ **手机横屏残余判 N/A（有证据）**。
- 附加：横屏转回竖屏后，团队面板（竖屏布局）**确实渲染失败回执行**（`b7l2_sheet0..5.xml`）。

## 6. B8 —— ISSUE-066 / ISSUE-065（FACT）

- **ISSUE-066 helper 逐字断言 = PASS**：安装对话框 helper 原文为
  「可用写法：npm:<包名>（走 App 内置 npm…）…git:/https:/ssh: 仍不可用（ISSUE-047）」——**不含** `npm:@foo/bar`。
- **ISSUE-065 清除语义 / 停引擎清空落点 = 阻塞（新立项 ISSUE-098）**：
  1. 登记 `fixtures/uidemo2.ts` 后引擎起不来：`引擎异常（已自愈 3 次）`；stderr 原文
     `Failed to load extension "…/uidemo2.ts": Cannot find module 'jiti'`（Require stack = `jiti-static-loader-*`）。
  2. 换纯 `.js` 夹具（`fixtures/uidemo2js.js`）**同样失败**（同一 jiti loader）⇒ 不是 TS 特例。
  3. 根因（回源）：`pi-apk/dist/core/extensions/jiti-loader.js` = `export { createJiti } from "jiti"`；
     `pi-apk/package.json` 声明依赖 `jiti@2.7.0`；但 `pi.tgz`/`npm.tgz` **均未打包 jiti 包**
     （0.87.1 时代在资产里，ISSUE-056:171）⇒ **assetVersion 7 回归**。
  4. 恢复实验：删 `--extension` 卡 + 清 `extensions` 编辑器（回读 `0 项`）⇒ 手动启动 **引擎运行中（已自愈 0 次）**。
- ⇒ B8 按验收「各有真机证据或明确放弃」收口：ISSUE-066 PASS；ISSUE-065 转 ISSUE-098 阻塞登记。

## 7. A8 残余 —— SAF 导入 E2E（明确放弃自动化，FACT 三重依据）

1. 入口条件（代码）：`app/lib/dir_picker.dart:340,408-411` —— 「免授权：导入系统目录」只在
   `_hasAccess == false`（未授「所有文件访问」）时渲染；本机 `appops get` = **allow** ⇒ 入口不出现（实测 5 屏无此控件）。
2. 无法制造未授权态：`appops set … deny` 与 `pm revoke …` 均 `SecurityException`
   （shell uid 2000 缺 `MANAGE_APP_OPS_MODES` / `REVOKE_RUNTIME_PERMISSIONS`，ColorOS Android 16）。
3. 系统 DocumentsUI 不可节点式自动化（与平板同结论，`VERSIONS-v1.2.33.md` §5 已给人工 30 秒路径）。
⇒ 保留人工路径：设置系统层去掉「所有文件访问」→ 工作区选择器 →「免授权：导入系统目录」→ 选目录 → 等进度弹窗。
（本机已验证选择器本体与「最近」入口正常：`shots/saf2_01_picker.png`。）

## 8. §7 手机侧装机冒烟（FACT）

| 项 | 结果 | 证据 |
|---|---|---|
| F1 内置工具开关 | `codemode`/`tool_search` 行存在（默认关） | `shots/s1_f1_top.xml` |
| F2 MCP 暴露面 | hub/drawer 22 套逐套截图（sweep）＋ hub 标题/按钮对稿 | `sweep/*/phone_portrait_mcp_hub.png` 等 |
| F3 `/tree` + `/import` | `/tree` 概览（11 条/端点 1/分叉 0）；`/import` 回执「✔ 已导入并切换…工作区：/storage/emulated/0/Download（已同步）」 | `spots2.txt` + `s2_02_import.png` |
| F4 资源页 | 技能/提示模板/主题三节 + 空态与目录说明逐字上屏 | `spots1.txt` + `s1_f4_page.png` |
| F5 图片渲染 | 导入图片会话 ⇒ 渲染 `图片 · image/png · 约 1.6 KB（点图放大）` | `s2_03_f5_chat_ime.png` |
| F6 安装确认框 | `确认安装目标` + 原样回显 target + **⚠ 安全提示 4 条** + `我已了解，安装`（未执行安装） | `f6b.txt` + `f6b_confirm.png` |
| ISSUE-092 同步 | `/import` 跨工作区后工作区同步到 Download；还原 `/cd` 回 `pi agent/workspace` | `spots2.txt` / `restore.txt` |
| A9 / B16 | 见 §2 | `s1_a9_on.png` / `fix_f6_b16.txt` |

## 9. 新立项 —— ISSUE-098（pi 1.0.4 资产缺 jiti）

- 文件 `pipocket/issues/ISSUE-098.md` + `INDEX.md` 行；影响面：**任何已登记扩展都会让引擎崩溃循环**
  （用户只能在设置里删掉登记才能恢复）；建议修法 = 重打包 `node_modules/jiti`（2.7.0）+ 「依赖清单↔tgz 成员」对账脚本。
- 证据：`diag/b8_crash_diag.txt`、`diag/diagnostics-2026-10-11T04-51-11-644095.txt`、`b8b/b8b_engine_notrunning.png`、
  `shots/live_now.png`、`jiti-probe/`（pi.tgz 解包与 package.json 依赖）。

## 10. 设备还原（FACT，终态）

- 主题 = **21 PiPoC 暖白典雅**（`select_theme(21)` + 复核 canvas Δ0 + `rst/rst_theme21.png`）；
- 工作区 = `/storage/emulated/0/pi agent/workspace`（页头逐字）；
- 扩展 = 0 项（`--extension` 卡已删、编辑器 `0 项`）；MCP 服务 = 0（引擎卡实测 ×0）；HTTP 代理 = 空（回读 `['']`）；
- 删除探针会话：F3 导入 1 条、F5 图片 1 条、`连通性自检` 3 条；删除设备夹具 `f3probe2.jsonl` / `f5session.jsonl`；
- 旋转恢复自动、`screen_off_timeout` 回 300000；已授「所有文件访问」保持原状（未改）。

## 11. 仍未验证 / UNKNOWN（不得当 PASS）

- **UNKNOWN**：真实 provider 场景下的手机侧 B4 中止文案、093 附图能力提示、094 冷启动导出、095 重命名可见化、
  096/097 npm 路径自愈、A3 压缩停止键 —— 本轮未在手机逐项重跑（代码共享；平板 v1.2.16→24 已验）。
  判定方式 = 后续在手机上逐项复跑（零成本样本可复用本次的黑洞代理/夹具）。
- **UNKNOWN**：A8 导入进度弹窗真机截图（需人工触发；与平板同）。
- **UNKNOWN**：F2 的 `exposure` 抽屉「写入生效」语义（手机无可用 MCP 端点；平板 v1.2.1 已验）。
- **UNKNOWN**：ISSUE-098 修复前，ISSUE-065 手机侧清除语义无法复测（阻塞项已立项）。
- **UNKNOWN**：22 套中渐变类主题（03/17/18/20）的「稿↔机」逐元素级差异（当前为主色覆盖率 + 定性）。

## 12. 文件索引（本目录）

- 冒烟：`smoke/`；标定：`cal/`；主题 sweep：`sweep/01..22/`（每套 7 图 + `status.json`）、`sweep_tmp/verify_*.png`；
- 比对：`COMPARE.md`、`IDENTITY-RECHECK.md`；
- B7：`b7.txt`、`b7_land.txt`、`b7_land2.txt`、`b7l2_sheet*.xml`、`b7/`、`b7l2/`；
- B8/ISSUE-098：`b8.txt`、`b8b.txt`、`diag/`、`jiti-probe/`、`b8b/`、`shots/live_now.png`、`swap.txt`、`cleanup_ext2.txt`、`clear3.txt`；
- §7：`spots1.txt`、`spots2.txt`、`f6b.txt`、`fix_f6_b16.txt`、`s1/`、`s2/`、`f6b/`、`fix/`；
- A8：`saf2.txt`、`safp.txt`、`saf2_01_picker.png`、`saf2_02_system.png`（若生成）；
- 还原：`restore.txt`、`rst/`；
- 脚本：`tools/*.py`（可复用；坐标一律 dump 现算）。
