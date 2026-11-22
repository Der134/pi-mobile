# DS2-R13：扩展 UI 四类弹窗 + multiSelect 实测；release 语义下弹窗复验（2026-11-09）

> 前序：[DS2-R12](../DS2-R12/README.md)（deepseek-flash 实测 + 输入弹窗 controller 生命周期修复）。
> 本轮延续用户指定环境：**deepseek-flash、思考关**；设备 = 平板 `02888C1205441540`。
> 共享仓库、正式包 `com.pipocket.pipoc` 与用户数据未触碰；测试物以 probe- 前缀命名并在收尾删除。

## 1. 本轮目标

关闭 R12 遗留的两个 UNKNOWN：① 弹窗 primitive 全覆盖（select/input/confirm/editor，及 multiSelect 路径）；
② release 构建（Dart asserts 关闭）下弹窗行为复验。

## 2. 四类弹窗 primitive（debug 包，FACT）

测试扩展 `scripts/probe-ui-dialogs.ts` 注册本地命令 `/probe-dialogs`（无模型调用），在命令 handler 里依次调用
`ctx.ui.select` → `ctx.ui.input` → `ctx.ui.confirm` → `ctx.ui.editor`，结果写入 PROBE_LOG。

App 侧依次作答（每步截图）：选 `probe-opt-A`、输入 `probe-typed-input`、点「是」、editor 保留 prefill 点「发送」。

| primitive | App 原生 UI | 扩展收到值（probe log） | 截图 |
|---|---|---|---|
| select | 底部弹层（title=probe-select-title，选项 A/B + Type something + 取消） | `probe-opt-A` | `ui-1-select.png` |
| input | AlertDialog（title=probe-input-title，hint=probe-placeholder） | `probe-typed-input` | `ui-2-input.png` |
| confirm | AlertDialog（title=probe-confirm-title，否/是） | `true` | `ui-3-confirm.png` |
| editor | AlertDialog 多行（prefill=probe-prefill） | `probe-prefill` | `ui-4-editor.png` |

**FACT**：四步全部成功，App 全程存活（`alive=True`），无红屏；引擎日志留下成对 `[ext-ui select/input/confirm/editor]` +
`[ext-ui reply]` 帧（`evidence/tablet/probe-ui-dialogs.log`、`r13-engine-log-after-restore.log` 的 22:58 段）。

> 过程记录（FACT）：最初把弹窗放在 `session_start` handler 里，pi 在发出 select 后立即 `异常退出 code=0`；
> 改为本地命令触发后正常。INFERENCE：**在 session_start 里阻塞等待 UI 回执不受支持**，扩展应在命令/工具 handler 里弹窗。

## 3. multiSelect 路径（deepseek-flash，FACT）

提示词要求模型调用 `ask_user_question`（multiSelect=true，Alpha/Beta/Gamma）。App 渲染为 input 弹窗，标题包含选项列表与
说明文字（"Enter the numbers of all that apply, comma-separated (e.g. "1,3")…"）；输入 `1 2` 后发送。

会话 JSONL 原文（`r13-session-multiselect.jsonl`）：
- toolCall：`{"questions":[{"header":"Features","question":"Which features do you want?","multiSelect":true,…}]}`
- toolResult：`User has answered your questions: "Which features do you want?"="Alpha, Beta".`
- assistant：`You selected Alpha and Beta.`

## 4. release 语义复验（FACT）

### 4.1 构建方式（测试专用，非产品配置）

为避免覆盖用户的正式包，同时让 release 包复用已有 App 数据（provider/扩展配置）：
- 复制 R12 源码树，在 `android/app/build.gradle.kts` 的 release buildType 加测试配置：
  `signingConfig=debug`、`applicationIdSuffix=".leadrecheck.debug"`（与测试包同 id）、`versionNameSuffix="-releaseprobe"`；
- `flutter build apk --release --target-platform android-arm64` → **AOT**：APK 内 `lib/arm64-v8a/libapp.so` 存在、
  `assets/flutter_assets/kernel_blob.bin` 不存在；aapt 显示 `debuggable=false`（无 application-debuggable 标记）。
- APK：`4bce72223bb94ed82035ce11794d4c0bcfd52cec6c6a4aef8dd36ba25da3aecf`（147,227,424 B，versionName `1.4.4-releaseprobe`）。
- 构建配置补丁：`patches/R13-releaseprobe-build-config.patch`（**仅测试用，禁止用于产品发布**）。

> 过程记录（FACT）：先试过 `isDebuggable=true` 的"release 变体"，产物含 `kernel_blob.bin` 且无 `libapp.so`
> （实际是 debug Dart），不能代表 release 语义，已弃用。

### 4.2 覆盖安装与结果

`adb install -r` releaseprobe APK 覆盖测试包（同包名/同签名/同 versionCode ⇒ 应用数据保留），启动后：
- `FACT`：数据保留——聊天页仍显示 `deepseek · deepseek-flash`；engine_args/扩展/设置均可用，引擎正常启动；
- `FACT`：`/probe-dialogs` 触发四类弹窗，App 逐类作答，release 运行期 probe log（pid 32026，23:10:30–23:10:56）记录：
  `select=probe-opt-A`、`input=rel-input`、`confirm=true`、`editor=probe-prefill`、`done`；App 全程存活、无红屏；
- `FACT`：引擎日志同时间段的 `[ext-ui select/input/confirm/editor]`+reply 帧完整（恢复 debug 包后用 run-as 读取，
  帧产生于 release 运行期间）；
- `FACT`：测试后 `adb install -r` 恢复 R12 debug APK，安装态 sha 复核 = `bbfd8619…`，数据仍保留（provider/model 可见）。

**结论（INFERENCE，不是产品 release 验证）**：R12 的输入弹窗 controller 生命周期修复在"release Dart 语义（asserts 关闭）"下
未出现任何弹窗异常；结合 `ChangeNotifier.debugAssertNotDisposed` 仅 debug 生效的源码事实，R12 红屏风险可判定为 debug-only。
正式 release 包（release 签名、`com.pipocket.pipoc`、覆盖升级）仍需单独验证——本轮未做。

## 5. 收尾（FACT）

- 已删除当轮测试配置：`engine_args.json`、`pihome/extensions/probe-ui-dialogs.ts`、`probe-ui-dialogs.log`、
  `settings.json` 的 `packages`；复读为空。
- 已停引擎：无 `pi` 进程、无 `ServiceRecord`；App 前台正常（30 节点）。
- 设备测试包 = R12 debug（`bbfd8619…`，`versionName=1.4.4-debug`）；用户的 DeepSeek provider/model 配置保留且未导出。
- 正式包 1.4.4、用户数据、R10–R12 交付、共享仓库均未改动。

### 5.1 收尾时发现的"引擎自动拉起"（FACT）

覆盖安装会以 SIGKILL 结束 App 进程，不会走正常停止路径，因此 `files/engine_active` 标记可能残留；
下一次前台拉起 App 会按既有设计"重开自动拉起"引擎（本轮收尾首次复读时即出现：无 pi→数秒后 pi 出现）。
正确收尾流程：先在引擎页点「停止引擎」（标记随之删除），再 force-stop/重启并复读。
最终复读（23:2x）：无 `pi` 进程、无 `engine_active`、无 `ServiceRecord`，App 前台正常（31 节点）。

## 6. UNKNOWN

1. **正式 release 包**（release keystore、`com.pipocket.pipoc`）的弹窗行为与覆盖升级/恢复未验证；本轮只验证了"release Dart 语义"。
2. 弹窗**超时自动关闭**路径（`_arm(timeoutMs)`/`_DismissOn` removeRoute）未实测：probe 无法设置扩展侧 timeout。
3. multiSelect 的 `; custom answer` 混合输入、editor 实际改写文本（本轮只保留 prefill）未测。
4. 手机端未验证（当前无手机设备连接）。
5. 原始两次「清理超时」根因仍未复现。

## 7. 交付清单

- `artifacts/pipocket-r13-releaseprobe.apk`（测试用 release 变体，**非产品**，debug 签名）
- `patches/R13-releaseprobe-build-config.patch`（测试构建配置，勿用于发布）
- `scripts/`（probe 扩展、四类弹窗驱动、multiSelect、release 复验、收尾与证据提取脚本）
- `evidence/tablet/`（四类弹窗/多选/release 各步截图、UI dump、probe log、引擎日志、会话 JSONL、日志帧提取）
- `evidence/host/`（两次 release 构建日志）
- `checks/BUILD-RESULT-R13.json`、`checks/SHA256.json`
