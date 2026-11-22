# DS5/DS6 leader 直接修复：平板受控模型 + /probe-state 真实往返

**FACT 事实｜范围**：用户要求 DS5/DS6 遗留问题由 Leader 直接修复，不再退回 DS5/DS6。本轮仅使用**自有独立 debug 包**、本地 faux provider 与真实平板；不使用真实 key/OAuth/计费；不改正式包；结束卸载并复读。资产 17 是阶段 A 预检字节，不能据此关闭最终组合/恢复配对。

## 1. 设备与身份

- 平板 `02888C1205441540`（25053RP5CC，arm64-v8a，wm size 2136×3200；操作前/后前台均为 `com.miui.home`）。
- APK：`pipocket-ui-probe-debug.apk`，192,887,497 B，SHA256 `7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9`；包名 `com.pipocket.pipoc.leadinspect973396fcfbcb.debug`，1.4.4-debug/253。
- 既有包：`com.pipocket.pipoc` 1.4.4/253 与 `com.pipocket.pipoc.debug` 1.4.4-debug/253（后者归属未明）均未操作。
- 安装：`adb -s … install -r -d <apk>` → `Success`，11.4 s；安装日志见 `install.json`。

## 2. 引擎资产与受控模型布置

- App 页面点击“安装引擎资产”：marker `{"assetVersion":17,"files":6422,"installedAt":"2026-11-06T09:14:02.808054Z"}`（`engine-marker.json`），引擎页显示 `pi 1.5.0 / assetVersion 17 / Node 26.4.0 / arm64-v8a`。
- 仅本包私有目录布置：
  - `files/pihome/settings.json`：`{"defaultProvider":"w4faux","defaultModel":"w4-model","defaultThinkingLevel":"off"}`（sha256 `6e1df570…`）。
  - `files/engine_args.json`（支持根，非 pihome）：`{"args":["--offline"],"env":{"W4_FAUX_SCRIPT_FILE":"/data/user/0/<pkg>/files/probe-script.json"}}`（sha256 `d6d69156…`）。**原始失败保留**：首次误放到 `files/pihome/engine_args.json`，环境变量未注入，faux 队列为空（UI 报“No more faux responses queued”）；移到支持根并重启引擎后通过。
  - `files/pihome/extensions/probe-faux.ts`（sha256 `99ff3c10a6020115938f93cecae3d76d7988bc69e2b2c5fbfa8e29f49af7691c`，设备回读一致）：仅注册 `w4faux/w4-model`，baseUrl `http://127.0.0.1:0`，dummy key。
  - `files/probe-script.json`：10 条 `{"text":"PROBE-FAUX-OK"}`（首次 1 条被上下文预热消耗，改多条；sha256 见 fixtures-push/回读日志）。
- 引擎实际环境（`/proc/15649/environ`，`engine-environ.txt`）：`W4_FAUX_SCRIPT_FILE=…/files/probe-script.json`、`HOME=…/files`、`PI_CODING_AGENT_DIR=…/files/pihome`、`TMPDIR=…/files/../cache`、`PIPOCKET_LENS_*` 等；无真实供应商变量。
- 引擎日志：17:21:43 启动；17:26:18 退出 code=143；17:26:52 重启（enginePid 15649）。

## 3. /probe-state 往返（两次新 nonce）

| # | nonce | ok | model | enginePid | generationId | sessionId | leafId | 文件 sha256 |
|---|---|---|---|---|---|---|---|---|
| 1 | `leadpst-20261106-b6d7ad4d416c` | true | w4faux/w4-model | 14267 | 1 | `01a1b029-fb1f-71f3-a122-6d032ed100fd` | `0cc01f2d` | `fe5c906550e56daa73a15ef3315ad7f8d66a609be1cafab1b857fcfd140da835` |
| 2 | `leadpst-b-3bee49b315e159` | true | w4faux/w4-model | 15649 | 2 | `01a1b02e-b3f5-74f5-a3b0-ddade10c9338` | `345f3692` | `754a671b39712ddf7973071c014c31b93cbcd21b2dd6c20d50d5834d0f6ee8b6` |

- 两次均 `isStreaming:false`、`isCompacting:false`；快照由 App 通过真实 RPC `get_state`×2 + `get_tree`×2 双读生成（源码 `session_manager.dart:504-559`）。
- UI 证据：`probe-send-post.json/png` 与 `final-ui.json/png`；显示 `w4faux · w4-model`、`思考 关`、`$0.00`、两条“本地状态查询完成。”。
- 本地命令不外发：发送后仍 `0 轮 · 0 步`、`0 tok`、`$0.00`、`0 条`（#1 时点）。

## 4. 受控 faux 消息往返

- 输入：`Reply with exactly PROBE-FAUX-OK`；助手回复：`PROBE-FAUX-OK`（`final-ui.png` 目视确认；`faux3-send-post.json` 文本节点）。
- 设备侧 session JSONL（`2026-11-06T09-26-53-175Z_01a1b02e-b3f5-74f5-a3b0-ddade10c9338.jsonl`，sha256 `7cb6a76877d591a7fcd53840f39702e6dd51aabc0b7024c3721f6e25fd3786a0`）：6 行；`model_change provider=w4faux modelId=w4-model`；`thinking_level_change=off`；user 文本；assistant 文本 `PROBE-FAUX-OK`，`api/provider/model=w4faux`，`usage.input=0, output=4`。
- UI 汇总：`1 轮 · 1 步 · 1.4k tok · 缓存命中 0.0%`、`$0.00`、`3 条`。无真实计费调用；未配置真实凭证。
- 首次 1 条 faux 响应被预热消耗导致“No more faux responses queued”的失败已原样保留在 `faux-send-post.json`，不作为产品缺陷。

## 5. XML 137（保持开放）

- **FACT**：本轮同一平板 `uiautomator dump /sdcard/ui.xml` 连续成功 ≥10 次，节点 29–43 个、均带精确 `package` 属性；每次 dump 的 XML/PNG/哈希均留证（`launch/chat-initial/engine-*/final-ui` 等）。
- **UNKNOWN**：DS6 记录的“原生 XML dump 两次返回 137”未在本轮复现，根因仍未定位；不宣称已修复，保留开放。

## 6. 清理与复读（FACT）

- 页面停止引擎 → `am force-stop` → `adb uninstall` = `Success`（exit 0）。
- 复读包列表：`pm list packages | grep leadinspect` = 空；正式包仍 `versionCode=253 minSdk=24 targetSdk=36 |     versionName=1.4.4`；`com.pipocket.pipoc.debug` 仍 `versionCode=253 minSdk=24 targetSdk=36 |     versionName=1.4.4-debug`（未操作）。
- `adb forward --list` 为空（没有创建 forward）。设备侧测试文件 `/sdcard/ui.xml`、`/sdcard/probe-launch.xml` 已删除并复读不存在。
- 前台：`mCurrentFocusedWindow = com.miui.home`；截图 `after-cleanup.png`（sha256 `78d4abaa6f612ecb9a792c65db07d5b13c9f2ba9095f675328edf3ce5c4e310b`）。

## 7. 未关闭项

- 同包最终设备矩阵、六包/schema 消费、真实模型、512K/取消/生命周期、正式覆盖恢复与手机：均未验证。
- 本轮探针包已卸载；后续如需继续需按同一身份重装并重新布置（APK 与脚本留存）。
- 资产 17 仅为阶段 A 预检字节；最终身份必须由 DS2 输入接收后另分配。