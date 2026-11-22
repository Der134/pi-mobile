# CHANGELOG.md

> **本文件 = 做过哪些修改 / 版本回顾**。**排序方向：按日期倒序（最新在上）**。
>
> **单一权威源声明**：**本文件是项目进度的唯一权威源**。进度只写本文件
> （+ `pipocket/docs/progress.md` 过程明细与真机验收明细；`pipocket/docs/acceptance.md` 只记验收结论）。
> **禁止**再在根 `项目记忆.md`、`.workbuddy/memory/**` 等处并行维护同一份进度
> （历史双源漂移：`pipocket/docs/progress.md` 表头曾停在 phase-68 / v1.0.6，见 [LESSONS.md](LESSONS.md)）。
>
> 已更正（2026-10-06）：原记录「`pipocket/docs/progress.md` 当前代码基线 = **phase-84**（2026-09-28）/
> 本轮发布版本 **v1.1.7 / 119**」→ 现「**phase-86 / v1.1.10 / 122**」——该文件第 3-6 行表头落后于
> 自身后文（同文件 `:2235` 已是 phase-86 段），属**文件内自相矛盾**，引用时一律以 phase-86 / v1.1.10 为准
> （依据：`pipocket/docs/progress.md:3-6` vs `:2235`、`:2239-2240`；`pipocket/app/pubspec.yaml:19`；
> T1 `VERIFY-STALE.md` S4 与 A-00）。
> 根 `项目记忆.md` 已归档为 `archive/项目记忆-2026-09-20_2026-09-29.md`，其内「唯一权威进度源」等
> 反向声明一律作废（映射见 [archive/README.md](archive/README.md)）。
>
> 相关：[PROJECT.md](PROJECT.md)（项目是什么）、[MEMORY.md](MEMORY.md)（长期知识）、
> [TODO.md](TODO.md)（下一步）。规范原文归档于
> [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。

---

## 代码基线（代码 HEAD ≠ 交付产物，必读）

**代码 HEAD = `00c1932`**（完整哈希 `00c193259c19c32e5e98d5db7fc7e46689d1ad4d`）。
phase-86 的交付提交 `6718864` 之后另有 **4 个提交**：`5aa077a` / `9539fde` / `e3466d5` / `00c1932`
（来源：本次 `git -C pipocket log --oneline 6718864..HEAD` 与 `git -C pipocket rev-parse HEAD` 实测输出）。

⚠️ **最后交付产物 v1.1.10 / 122 构建于 `9539fde` 之前**（`9539fde` 含 `app/lib/engine_setup.dart`
改动——`git show --stat 9539fde` 实测 `59 ++++----`）⇒ **HEAD 与交付产物存在已知差异**：
交付的 v1.1.10 APK 内仍是 `extractNpm` 的**旧写法**（降级修正晚于构建），该修正**随下一版交付**
（该路径在包内 `npm.tgz` 存在时不可达，实际影响有限）。
登记见 [FAILURES.md](FAILURES.md) F-020（`:39`、`:467`）与 [TODO.md](TODO.md) B9（`:93`）。

> **口径区分**：**phase / 交付基线** = phase-86 / v1.1.10 / 122（见下方版本总表）；
> **代码基线** = HEAD `00c1932`（本小节）。两者不可互相替代——引用「代码到哪了」必须用 HEAD，
> 引用「用户拿到哪一版」必须用交付版本（来源：T1 A-27）。

---

## 版本总表（当前交付 = v1.1.10 / 122）

| 版本 | phase | 日期 | 要点 | 产物 |
|---|---|---|---|---|
| **v1.1.10 / 122** | phase-86 | 2026-09-29 | 六项拍板：ISSUE-069 横屏 IME 遮 rail / ISSUE-075 会话切换反馈 / ISSUE-073 D-C 资产过期条 / ISSUE-061 诊断面 / **O8 内置 npm（assetVersion 5→6）** | `pipoc-v1.1.10` 73,747,214 B / `pipog-…` 73,735,398 B |
| v1.1.9 / 121 | phase-86 | 2026-09-29 | ⚠️ **同 phase 中间产物，从未交付**（只装测试机；产物已删除并升版） | 未入库 |
| v1.1.8 / 120 | phase-85 | 2026-09-29 | **F3 落地（ISSUE-072，已修 + 真机 PASS）** + 手机侧接管起步 + 设备清理 | `pipoc-v1.1.8` 70,357,349 B |
| v1.1.7 / 119 | phase-84 | 2026-09-28 | F1/F2 修复（ISSUE-070/071）+ 四栏 + 版本位；**消除「两个 118」** | `pipoc-v1.1.7` 70,357,213 B |
| v1.1.6 / 118 | phase-83/84 | 2026-09-28 | ⚠️ **曾存在多套不同产物同号**（平板 F1/F2 修复包 vs 手机侧版本位包） | 见 `pipocket/releases/VERSIONS-v1.1.7.md` |
| v1.1.5 / 117 | phase-81 | 2026-09-28 | ISSUE-067 旋转丢引擎页回执修复；手机 360dp 复验 | `pipoc-v1.1.5` 70,355,989 B |
| v1.1.4 / 116 | phase-80 | 2026-09-28 | A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node | `pipoc\|pipog-v1.1.4` |
| v1.1.3 / 115 | phase-79 | 2026-09-27 | ISSUE-056 尾项补验 + **修掉 v2 上屏回归** | `pipoc\|pipog-v1.1.3` |
| v1.1.2 / 114 | phase-77/78 | 2026-09-27 | 四栏宽屏真机验收 + 平板专有缺陷修复（ISSUE-064） | `pipoc\|pipog-v1.1.2` |
| v1.1.1 / 113 | phase-76 | 2026-09-27 | 手机端顶栏重排 + 全页体检 + E2E 三项（ISSUE-063） | `pipoc\|pipog-v1.1.1` |
| v1.1.0 / 112 | phase-72~74 | 2026-09-26 | **v2 UI 重构：双风格双 App**（PiPoC/PiPoG，包名切换） | `pipoc\|pipog-v1.1.0` 各 67.1MB |
| v1.0.6 / 106 | phase-67/68 | 2026-09-25 | compact `success` 判定修复 + `httpIdleTimeoutMs` 接入设置页 | `pipocket-v1.0.6` 58,585,838 B |
| v1.0.5 / 105 | phase-65/66 | 2026-09-25 | 引擎卡文案接真值 + compact 回执真数字 | `pipocket-v1.0.5` 58,586,182 B |
| v1.0.4 / 104 | phase-64 | 2026-09-25 | O4 在线回归：steer / followUp / compact / fork 全通 | `pipocket-v1.0.4` |
| v1.0.3 / 103 | phase-63 | 2026-09-25 | 新增 `BridgePermissionActivity`（ColorOS 拒绝 shell grant） | `pipocket-v1.0.3` |
| v1.0.2 / 102 | phase-62 | 2026-09-25 | ISSUE-058 三件尾巴全落代码 | `pipocket-v1.0.2` 58,585,030 B |
| v1.0.1 / 101 | phase-61 | 2026-09-24 | 渲染层二期 + 四件；**assetVersion 4→5** | `pipocket-v1.0.1` 55.9MB |
| v1.0.0 | phase-12 | 2026-09-20 | 首个签名 release APK（RSA 4096 / 30 年 / CN=PiPocket） | `pipocket-v1.0.0` 54.8MB |

（版本行来源：`pipocket/docs/acceptance.md:84-99`、`pipocket/releases/VERSIONS-v1.1.7.md`、`VERSIONS-v1.1.8.md`、
`VERSIONS-v1.1.10.md`；`pipocket/docs/progress.md:2239-2242`、`:1687-1689`、`:2051-2052`）

## 时间线（倒序）

### 2026-09-29 — phase-86：六项拍板落地（v1.1.10 / 122）
- ISSUE-069 横屏 IME 遮左 rail 修复 PASS（手机，**观测版本 v1.1.9/121**）；ISSUE-075 会话切换反馈修复 PASS（平板）；
  ISSUE-073 D-C 资产过期条修复；ISSUE-061 诊断面 PASS（**stall 仍「不可判定」**，不得写成「已解决」）；
  **O8 内置 npm 11.19.0 端到端 PASS**（原 `spawn npm ENOENT` 已消除）。
- 引擎资产 **assetVersion 5→6**；首启走通「引擎资产已过期 → 重装 → 启动」链路。
- 闸门：`dart analyze` 零问题；`tools/run-logic-tests.ps1` **24/24**。
- （来源：`pipocket/docs/progress.md:2235-2259`、`:2365-2370`；`pipocket/docs/acceptance.md:99-101`）

### 2026-09-29 — phase-85：v1.1.8（F3 落地 + 手机侧接管）
- **F3 = ISSUE-072（聊天页统计条独立 SP 读方）已修 + 真机 PASS**：`chat_page.dart` +38/−4，
  改为订阅共享 `engineSelfTestReceipt` + 32 字符截断；tb-dev 七条判据全 PASS；v1.1.10/122 复验不回归。
- 手机侧接管（task-28/30）起步；设备清理。
- （来源：`pipocket/docs/progress.md:2047-2077`；`pipocket/docs/acceptance.md:225`；T1 A-01）

### 2026-09-28 — phase-84：ISSUE-067 判别面被证伪并重定位 + F1/F2 修复（v1.1.5 → v1.1.7/119）
- 判别面证伪（平板 `tablet`↔`wide` 是同构 `Row` ⇒ `_EnginePageState` 不重建，「三档回执都在」属平凡通过）；
  F1/F2 修复；统一发布 bump `1.1.7+119`（**消除此前「两个 118」**）。
- ⚠️ **本段属历史快照**：`pipocket/docs/progress.md:1946` 在此段记 F3「未修」，**已被 phase-85 取代**
  （F3 = ISSUE-072，phase-85 已修 + 真机 PASS）——引用时不得当成当前状态（T1 A-02）。
- （来源：`pipocket/docs/progress.md:1848-1901`、`:1946`、`:2057-2077`）

### 2026-09-28 — phase-82/83：手机侧取证与独立验证（v1.1.5/117 → v1.1.6/118）
- 图片附件模型描述 PASS、工作区 `/sdcard/Documents` PASS、App 版本位上屏 PASS；
  两轮均**未改代码/文档**（`git status` 干净）。
- （来源：`pipocket/docs/progress.md:1796-1841`；`pipocket/docs/acceptance.md:19-24`）

### 2026-09-28 — phase-80/81：v1.1.4 / v1.1.5
- phase-80 三件收尾（A4 计数刷新 / O10 装包回显 / O2·D5 bash 可用 node）；
  phase-81 手机侧复验 + ISSUE-067（旋转丢引擎页回执）修复。
- （来源：`pipocket/docs/progress.md:1512-1568`）

### 2026-09-27 — phase-75~79：v1.1.0 → v1.1.3
- phase-75 平板收尾；phase-76 手机端 v1.1.1（ISSUE-063）；phase-77 四栏宽屏验收（ISSUE-064）；
  phase-78 O5 图片附件实测；phase-79 抓到并修掉 **v2 上屏回归**（ISSUE-056 尾项）。
- （来源：`pipocket/docs/progress.md:1303-1510`；`项目记忆.md:1457-1545`）

### 2026-09-26 — phase-72~74：v2 UI 重构（双风格双 App，v1.1.0/112）
- 用户拍板「先 B（暖白 PiPoC）后 A（深色 PiPoG）」，两个独立 APK、数据不互通；自绘图标；
  字体内置（Noto Sans/Serif SC + JetBrains Mono 子集）；保留亮度三档、取消种子色。
- 单包 `com.pipocket.pipocket` 不再交付（同名覆盖升级不成立、数据不迁移）。
- （来源：`pipocket/docs/progress.md:1060-1079`；`pipocket/docs/acceptance.md:92`）

### 2026-09-25 — phase-63~71：v1.0.2 → v1.0.6
- phase-63 Termux 开发链补全 + 桥权限真 bug（v1.0.3）；phase-64 O4 在线回归（v1.0.4）；
  phase-65/66 ISSUE-059/060（v1.0.5）；phase-67/68 ISSUE-061 根因定位 + `httpIdleTimeoutMs`（v1.0.6）；
  phase-69 v1.0.6 装机；phase-70/71 发现并离线定位 ISSUE-062。
- （来源：`pipocket/docs/progress.md:689-1058`；`项目记忆.md:1347-1453`）

### 2026-09-24 — phase-56~62：引擎升级 0.85.1→0.87.1 与渲染层
- **phase-56**：引擎资产升级 0.85.1→0.87.1（**当时 assetVersion 4**，photon 恢复），commit `4cbd072`。
- phase-57~59 ISSUE-056 extension_ui 桥 + 渲染层一期；phase-60 LaTeX/mermaid 本地出图；
  phase-61 四件（**assetVersion 4→5**，v1.0.1）；phase-62 ISSUE-058（v1.0.2）。
- （来源：`pipocket/docs/progress.md:25`、`:631-702`、`:647`、`:661`）

### 2026-09-23/24 — phase-49~55：设备端安卓开发（Termux 路线）
- phase-49 ISSUE-050 后台保活三层加固（commit `ea536c2`）；phase-50 ISSUE-051 PiPocket ↔ Termux 桥端到端 PASS
  （commit `2453926`）；phase-51~55 设备端 Kotlin / Gradle 探针 / Gradle 产品化 / Compose 探针 / Compose 产品化
  （ISSUE-052~055）。
- ⚠️ **登记口径（T1 S7）**：phase-51~55 **未登记在 `pipocket/docs/progress.md` 顶部里程碑表**，
  但其验收台账完整保留在 `pipocket/docs/acceptance.md` §8~§11（`:253`/`:270`/`:287`/`:299`）与
  `pipocket/issues/ISSUE-052~055.md`（均 PASS）——**不是「全项目无记录」**。
- （来源：`pipocket/docs/progress.md:10`、`:127-144`、`:172-312`）

### 2026-09-22 — phase-42~48：手机窄屏 + 双修 + 平板验收 + 插件生态
- phase-42 ISSUE-042 窄屏自适应；phase-43 ISSUE-043 聊天列表拖不动；
  phase-44 ISSUE-044 内置 bash 全废 + 工具卡实时输出（**两个 bug 互相掩盖**，commit `984c265`）；
  phase-45 平板全链路 + ISSUE-045；phase-46 删冗余测试（`acc80f9`）；
  phase-47 ISSUE-047 插件实测装不上（`836ac0c`）；phase-48 ISSUE-048 补 git **NO-GO 全量回滚**
  + ISSUE-049 archify 装成（`a88851e`）。
- （来源：`pipocket/docs/progress.md:86-120`；`项目记忆.md:769-1043`）

### 2026-09-21 — phase-29~36：移动应用工程评审三连（A 可信 / B 底座观感 / C 功能缺口）
- phase-29 ISSUE-030（`eea2015`）/ phase-30 ISSUE-031（`daa2bc7`）/ phase-31 ISSUE-032（`49fb2f4`，
  **assetVersion 2 引入**）/ phase-32 ISSUE-033（`9fb0687`+`8ccf28c`）/ phase-33 ISSUE-034（`3693ba9`）/
  phase-34 ISSUE-035/036（`25e6eab`）/ phase-35 批次C / phase-36 二期小项。文档 commit `3d49ea9`。
- （来源：`项目记忆.md:611-750`；`pipocket/docs/progress.md:61-85`）

### 2026-09-20 — phase-01~28：从 0 到首个签名 release（v1.0.0）
- phase-01 A1 PRD + A3 issue 列表 + RPC 实测；**phase-04 B1 纯本机拍板**；phase-08 资产入 APK；
  phase-09 引擎服务化 + 聊天页 E2E；phase-11 去 God Object + 前台 Service（`21913e5`）；
  **phase-12 签名 release APK v1.0.0**（`f0b710b`）；phase-13 全供应商凭证录入（`b7e2ecb`）；
  phase-14 ISSUE-016 收官（`13057ae`）；phase-15 设置页 42 项（`53de1f3`）；phase-16 会话操作全量（`2a267b7`）；
  phase-17 release 重打追平（`478b79d`+`19d19f2`）；phase-18 ISSUE-022 第 1~3 项（`ed07af4`）；
  phase-19「错误被静默丢弃」修复（`e2655fe`，自称本 App 最严重 bug）；phase-20 剪贴板 key 解析截断（`94baa2b`）；
  phase-21/22 ISSUE-024 kimi 401 真因（`4b10c0d`/`3584813`/`4a44c94`）；
  phase-23~28 ISSUE-023/025/026/027/028/029。
- （来源：`pipocket/docs/progress.md:30-60`；`项目记忆.md:71-610`；`.workbuddy/memory/2026-09-21.md:112-547`）

> **去重说明（T1 A-13）**：2026-09-20 / 2026-09-21 两日的记录在根 `项目记忆.md` 与
> `.workbuddy/memory/2026-09-20.md`（553 行）、`2026-09-21.md`（200 行）**各有一份**（同源双份）。
> 本文件的这两日条目**以根 `项目记忆.md` 为权威源**，`.workbuddy/memory/` 侧仅作交叉核对，**不重复登记**。

## 发布口径与已知坑（写版本记录时必须遵守）

1. **assetVersion 必须同步 bump**：更新 `pi.tgz` / 内嵌 so / npm 资产时必须改
   `pipocket/app/assets/engine/engine_manifest.json` 的 `assetVersion`（ISSUE-032）；否则老用户升级后仍跑旧资产且无提示。
   演进：2（phase-31）→ 3（phase-44）→ 4（phase-56）→ 5（phase-61）→ **6（phase-86，当前）**。
   ⚠️ 引用「当前资产版本」**一律写 6**；`pipocket/docs/acceptance.md:35` 的「5」**该行过时**（同文件 `:101` 已写 5→6）——T1 A-23。
2. **重打 APK 后必须覆盖 `releases/`**（历史事故：release APK 落后代码 3 个 phase，见 [FAILURES.md](FAILURES.md)）；
   `releases/` 下任何新命名先查 `pipocket/.gitignore` 再 `git add -A`。
3. **「两个 118」教训**：同版本号曾存在多套不同内容产物 ⇒ phase-86 起把中间产物升版为 v1.1.10/122。
4. **版本归属双口径（T1 A-14）**：v1.1.9/121 是同 phase **中间产物、从未交付**（产物已删除、未入库）。
   凡引用 ISSUE-069/075 的版本号，须写明「**观测版 v1.1.9/121 / 交付版 v1.1.10/122**」。
5. **APK ↔ HEAD 全量对账仍是缺口**（`pipocket/docs/acceptance.md` §6 O1 未完全偿还）；
   phase-86 已做「源码冻结 drift=0 + 产物 sha256 与落地文件一致」，但未重做逐文件 mtime 反查。
6. **排序方向**：本文件**按日期倒序**；`pipocket/docs/progress.md` 是过程明细（正序追加）。
   两者**不得并行维护同一份进度**（单一权威源见文件头声明）。

## 规范依据（standards.txt）

对应职责表 `CHANGELOG.md = 做过哪些修改 / 版本回顾` 一行
（原文 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt) `:323`）。
standards.txt 未规定 CHANGELOG 的字段格式；本项目按 phase 时间线 + commit + 发布版本落地并
**标注排序方向**，并按 [AGENTS.md](AGENTS.md) §5.5 声明**单一权威源**。
