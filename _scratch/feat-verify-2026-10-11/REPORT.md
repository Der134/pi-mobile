# PiPocket 真机取证报告 —— 3B NEW 胶囊 / 4B 增量写入

- **设备**：平板 Xiaomi Pad 7S Pro `02888C1205441540`（**只动平板**；手机 `3B1647011PA00000` 全程零输入，见 §5）
- **App**：`com.pipocket.pipoc` v1.3.1 / versionCode **241**（FACT：`dumpsys package` 输出 `versionCode=241 minSdk=24 targetSdk=36`、`versionName=1.3.1`、`lastUpdateTime=2026-10-11 21:33:55`）
- **会话窗口**：2026-10-11 21:33–21:38（本地时间，设备日志同）
- **工具目录**：`_scratch/feat-verify-2026-10-11/tools/`（`tb.py` 为 adb 封装；`s0`–`s8` 为各阶段脚本）
- **证据根**：`_scratch/feat-verify-2026-10-11/`（`shots/` 截图+dump、`diag/` 诊断包、`run.log` 全程日志）
- **纪律执行**：全程未用系统返回键；每次点击前重新 dump；每个阶段断言前台包名（`mCurrentFocus` 含 `com.pipocket.pipoc`）与截图尺寸（`(2136, 3200)`，`hits rotation="0"`）；零模型调用（未点发送/连通性自检）。

---

## 1. 判据 → 结果 → 证据

### 1.1 3B「NEW 胶囊」——**PASS**

| 判据 | 结果 | 证据 |
|---|---|---|
| 聊天页 → 模型 chip 打开选择器 | PASS（chip `deepseek · deepseek-flash`，box `(225,223,753,276)`） | `shots/01_launch.xml:7`、`run.log` S2 |
| `opencode-go/claude-haiku-5-5` 行语义文本含 `NEW` | **PASS**：`'opencode-go/claude-haiku-5-5\nNEW\nClaude Haiku 5.5'`（`android.widget.Button`, clickable=true, box `(268,2540,1868,2700)`） | `shots/02b_picker_descs.txt:9` |
| 该行视觉上确有 NEW 胶囊 | PASS（白底浅粉胶囊，位于模型名右侧） | `shots/02_picker_open.png`（选择器打开态） |
| 「是否只有一个 NEW」 | **与前提不符（非缺陷）**：全表 35 行中 **2 行**带 NEW —— `claude-haiku-5-5` 与 `gpt-6-luna`；**haiku 行本身只有一个 NEW** | `shots/03_all_rows.txt`（35 行全量）、`shots/03_picker_00_descs.txt`…`03_picker_05_descs.txt` |
| 只看不选、Scrim 退出、复读「未切换模型」 | PASS：关闭后 `Scrim=0`、可见模型行 `=0`、chip 仍 `deepseek · deepseek-flash` | `run.log` S3：`SCRIM_AFTER_CLOSE=0`、`CHIP_AFTER=['deepseek ? deepseek-flash']`、`MODEL_ROWS_VISIBLE_AFTER=[]` |
| 退出后落回聊天页 | PASS（`08_final_chat.png` + `shots/08b_final.xml`） | `shots/08_final_chat.png` |

**关于「只有一个 NEW」的判定（FACT + INFERENCE）**

- **FACT**：设备上共 2 行带 NEW：`opencode-go/claude-haiku-5-5\nNEW\nClaude Haiku 5.5`、`opencode-go/gpt-6-luna\nNEW\nGPT-6 Luna`（`shots/03_all_rows.txt`）。
- **FACT**：源码把**两个 id 同时**列为 pi 1.1.0 新增 —— `pipocket/app/lib/model_picker.dart:25`
  `const pi110NewModelIds = <String>{'claude-haiku-5-5', 'gpt-6-luna'};`（注释同源说明为 `anthropic/claude-haiku-5-5`、`openai/gpt-6-luna`）。
- **INFERENCE**：因此「2 个 NEW」是**需求的正确实现**，不是 3B 的缺陷；`gpt-6-luna` 与 haiku 都属 pi 1.1.0 新增模型族。
  - 推翻条件：若需求原文确为「只有 haiku 应带 NEW」，则 `model_picker.dart:25` 的集合是错的（属实现问题，非真机取证问题）。
  - 另注：会话交接文案只点名了 haiku（`claude-haiku-5-5` / `gpt-6-luna` 两个模型都在「新增」描述里，但「读它的语义文本是否含 NEW（以及是否只有一个 NEW）」一句字面指向 haiku 行）⇒ 本报告把「haiku 行含 NEW」判 **PASS**，把「全表只有 1 个 NEW」判 **与代码设计一致、无需修复**。
- **FACT（旁证）**：`shots/04c_settings_descs.txt:11` 显示设置侧另有独立 `NEW` 徽标（`MCP 协议生态\nNEW\n(1.0.4)`），与本轮 3B 无关，仅说明 NEW 胶囊样式在别处复用。

### 1.2 4B「纯增量写回」——UI 层 **PASS**

判据：内置工具 `grep` 原始=关 → 打开 → 复读 checked → 关回 → 复读恢复。**写操作仅此两次**。

| 步骤 | 证据 | 结果 |
|---|---|---|
| 先枚举整卡 10 个开关（按 y 排序、逐个读 `checked`） | `shots/05_tools_state.xml`（10 个 `android.widget.Switch`，`checkable=true`） | 基线：`read/bash/powershell/edit/write=true`，`grep/find/ls/codemode/tool_search=false` |
| 拨 `grep`（box `(1916,484,2036,604)`，pre=false） | `run.log` S5 `TAP grep pre_checked=false` | — |
| 复读 | `shots/05b_grep_on.png` + `run.log` `ASSERT_ON: grep=true -> PASS` | **PASS** |
| 关回 | `run.log` `TAP grep pre_checked=true` | — |
| 复读 + 与原始全量对比 | `shots/05c_grep_off.png`；`run.log` `ASSERT_OFF: grep=false -> PASS`；`RESTORE_DIFF={} -> PASS(全等)` | **PASS（10 项逐项复原）** |

三态全量快照（`run.log` S5）：

```
A 原始  : {read:T bash:T powershell:T edit:T write:T grep:F find:F ls:F codemode:F tool_search:F}
B 打开后: {... grep:T ...}
C 关回后: {... grep:F ...}          # 与 A 逐项相同，RESTORE_DIFF={}
```

### 1.3 4B「落盘物证」——**PASS**（原始值 = 纯增量 `["+powershell"]`）

- **FACT（导出与拉回）**：引擎页「导出诊断包」按钮（desc 含 `导出诊断包`，box `(1845,1902,2044,1952)`）⇒ 新文件
  `/sdcard/Android/data/com.pipocket.pipoc/files/diagnostics/diagnostics-2026-10-11T21-38-07-274177.txt`
  （356,266 B），adb pull 成功落至 `diag/after-4b-diagnostics-2026-10-11T21-38-07-274177.txt`（**sha256 `0A93303D0BFD62FF60B5BC73C1CEFD6980EFB09EBC5A5AA99742752C08E53B1E`**）
- **FACT（settings.json 段，原样）**——`diag/after-4b-…txt:410-434`，同文另存 `settings_section.txt`：

```json
{
  "defaultThinkingLevel": "off",
  "shellPath": "/data/app/~~cxv4PjYDq1dCLgvpiMAJLg==/com.pipocket.pipoc-JsoqwFAc7TpJZts3T9JSWQ==/lib/arm64/libbash.so",
  "packages": ["npm:pi-subagents"],
  "hideThinkingBlock": false,
  "defaultTools": [
    "+powershell"
  ],
  "compaction": { "enabled": true },
  "retry": { "enabled": true },
  "npmCommand": [
    "/data/app/~~cxv4PjYDq1dCLgvpiMAJLg==/…/lib/arm64/libnode.so",
    "/data/user/0/com.pipocket.pipoc/files/npm/bin/npm-cli.js"
  ],
  "defaultProvider": "deepseek",
  "defaultModel": "deepseek-flash"
}
```

- **判定（FACT）**：`defaultTools = ["+powershell"]` —— **纯 `+` 增量**，**无任何 plain 全列表项**，**无 `+grep` / `-grep` 残留** ⇒ 判据「期望纯 `+/-` 增量」**PASS**。
- **FACT（该导出确属本次写操作之后）**：
  - 基线（变化前）诊断包 `diag/s0-2026-10-11T13-38-27.txt`（同设备同目录，来自**上一次安装**：其 `shellPath` 为 `~~SjCuCQs0Jm_…`，与本次安装的 `~~cxv4PjYDq1dCLgvpiMAJLg==` 不同）内容为 **plain 全列表**：
    ```json
    "defaultTools": [ "read", "bash", "powershell", "edit", "write" ]
    ```
    ⇒ 磁盘基线 = plain 列表（与 UI 基线 5 开 5 关一致）。
  - 故本次导出中 `["+powershell"]` **只能**由 4B 的新写回路径对那份 plain 基线迁移产生（旧路径会原样写 plain 列表）。
- **FACT（无中间态残留）**：`["+powershell"]` 里没有 `+grep`，说明开 grep 时那次写（预期 `["-read","-write","+grep","+powershell",…]`）**已被关回时那次写完整覆盖**；
  两次写都是整键替换（`settings_manager.dart:217` `writeSettings({'defaultTools': toggleTool(...)})` + `:44` `cur.addAll(patch)`）。
- **FACT（UI 文案与实现一致）**：设置页内置工具卡说明文本即为本轮语义（`shots/05_tools_state.xml`）：
  「…开关写回 defaultTools 的是纯增量：默认开而现在关 ⇒ -name，默认关而现在开 ⇒ +name，基线 = pi 1.1.0 的默认工具（read / bash / edit / write）…」

### 1.4 引擎工具集（可选观察）——**未变**

- **FACT**：诊断包无独立「引擎工具集」段落（全包仅 5 个段：引擎日志 / settings.json / auth.json / models.json / engine_args.json，`grep "^════"` 结果）。
- **FACT**：诊断包日志显示引擎在写操作前已启动（`21:35:00 ════ 引擎启动（cwd=/storage/emulated/0/pi agent/default）`），工具开关按设计**下次启动引擎才生效**；本会话未重启引擎，故当前引擎工具集仍为改动前的 `read/bash/powershell/edit/write`。
- **FACT**：设置页「内置工具 10」条目数未变（`shots/05_tools_state.xml`），10 个开关恢复原状。

---

## 2. FACT / INFERENCE / UNKNOWN 汇总

- **FACT**：平板实装 `com.pipocket.pipoc` v1.3.1 / versionCode 241，`lastUpdateTime=2026-10-11 21:33:55`。
- **FACT**：`claude-haiku-5-5` 行语义文本含 `NEW`（`shots/02b_picker_descs.txt:9`），且截图可见胶囊（`shots/02_picker_open.png`）。
- **FACT**：全表 35 行中出现 2 个 NEW（haiku、gpt-6-luna）；`gpt-5.6-luna` 无 NEW。
- **FACT**：`grep` 由关→开→关，两次复读分别 `true` / `false`，10 开关逐项复原（`run.log` S5）。
- **FACT**：导出诊断包中 `settings.json` 的 `defaultTools` = `["+powershell"]`（纯增量、无 grep 残留）。
- **INFERENCE**：`["+powershell"]` 是 4B 新路径对 plain 基线迁移的结果（依据：旧安装诊断包为 plain、旧实现只写 plain；推翻条件：若 v1.3.1 仍走旧路径，则应读出 plain 列表）。
- **INFERENCE**：「2 个 NEW 符合设计」依据 `model_picker.dart:25`。
- **UNKNOWN**：无阻塞性未知项。唯一口径待确认项：需求文字「是否只有一个 NEW」应理解为「haiku 行只有一个 NEW」还是「全表仅一个 NEW」——**待 Lead/需求方确认口径**，不影响本报告事实。
- **UNKNOWN（判据缺失说明）**：`settings.json` 原始文件本体（`<pihome>/settings.json`）**无法直接拉取**——`run-as com.pipocket.pipoc` 返回空（非 debuggable），应用私有目录 `files/` 亦不可列（`s0` 基线日志 `RUN-AS:` 为空）。本次判定改用**App 自带诊断包**（诊断包内含 settings.json 全文，且 md5 级可复核），判据充分性：导出物是 App 自己读盘后的原文，且基线/变更后两份导出互斥可辨；若要求「文件本体哈希」级物证，则需要 root 或 debuggable 构建。

---

## 3. 收尾断言（`run.log` S8）

| 断言 | 结果 |
|---|---|
| 前台仍 PiPocket | **PASS** `mCurrentFocus=Window{75c7b28 u0 com.pipocket.pipoc/com.pipocket.pipocket.MainActivity}` |
| 无残留选择器（Scrim=0） | **PASS** `SCRIM=0`、可见模型行 `=0`、`TOOL_SWITCHES_ON_CHAT=0` |
| 未切换模型 | **PASS** chip = `deepseek · deepseek-flash` |
| IME 未变 | **PASS** `com.iflytek.inputmethod.miui/.FlyIME` |
| 主题/深色未变 | **PASS** `Night mode: yes`（会话内未触碰外观） |
| 旋转设置未变 | **PASS** `user_rotation=0`、`accelerometer_rotation=1`（与基线一致）；截图 `(2136, 3200)` 竖屏 |
| 自动化临设已还原 | **PASS** `animator_duration_scale` 由 `0`（临时）恢复 `1`（= 基线值，`s1` 日志 `ANIM_BEFORE: 1.0`） |
| 设备侧测试残留 | **无**（未新增 MCP/扩展/夹具；唯一设备侧产物 = 诊断包 1 个新文件，属只增证据） |
| 手机零输入 | **PASS** 手机前台全程为 `com.pocketconservatory.android`（未唤醒/未点按），仅两次只读 `dumpsys`；本文档 `PHONE-untouched-foreground.txt` |

---

## 4. 证据索引

| 路径 | 内容 |
|---|---|
| `shots/01_launch.xml`、`01_launch.png` | 聊天页基线（chip 坐标、导航） |
| `shots/02_picker_open.png` | **选择器打开截图（NEW 胶囊可见）** |
| `shots/02b_picker_descs.txt` | 选择器首屏语义全量（第 9 行 = haiku 行含 NEW） |
| `shots/03_all_rows.txt` | 滚动枚举的 35 行全量清单（NEW 统计依据） |
| `shots/03_picker_0*.xml/_descs.txt`、`03_closed.png` | 滚动 6 轮原始 dump 与关闭后状态 |
| `shots/05_tools_state.xml` | 内置工具卡完整语义（10 开关 + 增量说明文案） |
| `shots/05a_before.png` / `05b_grep_on.png` / `05c_grep_off.png` | grep 关→开→关 三张截图 |
| `diag/s0-2026-10-11T13-38-27.txt` | **变化前**导出（plain 全列表，旧安装路径） |
| `diag/after-4b-diagnostics-2026-10-11T21-38-07-274177.txt` | **变化后**导出（`["+powershell"]`） |
| `settings_section.txt` | 变化后 settings.json 原文段（便于逐字复核） |
| `shots/08_final_chat.png`、`08b_final.xml` | 收尾状态（前台/无 Scrim/主题/IME） |
| `run.log` | 全阶段过程日志（含每步断言输出） |
| `PHONE-untouched-foreground.txt` | 手机未触碰证据 |

---

## 5. 结论

| 项 | 结论 |
|---|---|
| 3B NEW 胶囊（haiku 行含 NEW、只看不选、关闭后未切换模型） | **PASS** |
| 3B「全表只有一个 NEW」 | **与设计不符但非缺陷**：设备显示 2 个 NEW，源码 `model_picker.dart:25` 明确把两个模型都列为 pi 1.1.0 新增（→ 口径待确认，见 §2） |
| 4B 增量写入（UI 开关开→复读→关→复原） | **PASS** |
| 4B 落盘物证（`defaultTools` 为纯 `+/-` 增量） | **PASS**，原始值 `["+powershell"]`，无 `+grep`/`-grep` 残留 |
| 引擎工具集变化（可选） | **未变**（本会话未重启引擎，按设计下次启动生效） |
| 收尾状态 | **PASS**（前台 PiPocket / 无 Scrim / 主题与 IME 未变 / 临设已还原 / 手机零输入） |
