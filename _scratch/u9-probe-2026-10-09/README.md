# U9 探针证据 — codemode/quickjs-wasi 在目标 Node 上的可用性（2026-10-09）

> 一次性证据区（只增不删）。结论已外迁至 `pipocket/issues/ISSUE-081.md` 与根 `TODO.md` §7 F1。
> 判据来源：`RESEARCH.md` R16-U9（"`quickjs-wasi 3.6.2`（2 MB）在设备 `libnode.so v26.4.0` 上的加载与执行"）。

## 1. 探针方法（与 pi 内置 codemode 同代码路径）

| 步 | 做什么 | 对应 pi 真实路径 |
|---|---|---|
| A | `loadQuickJSWasm()` → `WebAssembly.compile(quickjs.wasm)` | `@earendil-works/pi-codemode/dist/wasm.js:9-23` |
| B | `CodemodeSandbox.execute()` 跑纯计算脚本 | `dist/runtime/host.js:345-361` → `worker_threads` Worker → `dist/runtime/worker.js:47-132`（QuickJS VM + WASI shim） |
| C | 注入 `echo` 工具，脚本内 `tools.echo({x:41})` | 工具桥（host.js:217-248 `handleCall` ↔ worker.js:59-94 `bridge`） |

- 被测 node = **设备上已安装 App（pipoc v1.1.75/187）自带的 `libnode.so`**（nativeLibraryDir），非另拷副本。
- 依赖库按 `engine_setup.dart:55-69` 清单从 `app/assets/engine/` 拷到 `/data/local/tmp/u9probe/libs` 并走 `LD_LIBRARY_PATH`。
- env 与引擎一致：`OPENSSL_CONF=/dev/null`（**首次未设即失败**，见 §3 run1 —— 与 `engine_service.dart:296` 的必要性互证）。
- 探针脚本：同目录 `u9_probe.mjs`（只读，不写任何文件）。

## 2. 结果（FACT，raw 原文）

run2（带引擎同款 env）：

```
U9_PROBE {"node":"v26.4.0","arch":"arm64","platform":"android",
"steps":{
 "importModule":{"ok":true,"ms":30},
 "wasmCompile":{"ok":true,"ms":41,"ctor":"Module"},
 "sandboxPlain":{"ok":true,"ms":317,"result":{"sum":2,"toolsType":"object","hasFetch":"undefined"}},
 "sandboxToolBridge":{"ok":true,"ms":139,"result":{"got":41,"from":"device-node","sum":42},"hostCalls":1}},
"totalMs":529}
```

解读（逐项）：

- **A/B/C 全 ok**：wasm 编译 41ms、QuickJS VM 起得来 317ms、工具桥往返 139ms、总 529ms ⇒ **U9 = PASS**。
- `hasFetch:"undefined"` = 沙箱内无 `fetch`（隔离语义成立，与功能书 §6.3 一致）。
- `hostCalls:1` = 宿主侧真的收到了脚本的工具调用（不是脚本自说自话）。

## 3. 本地基线（同一脚本，host Node —— 对照用）

```
U9_PROBE {"node":"v24.21.0","arch":"x64","platform":"win32",
"steps":{"importModule":{"ok":true,"ms":12},"wasmCompile":{"ok":true,"ms":8,"ctor":"Module"},
"sandboxPlain":{"ok":true,"ms":121,...},"sandboxToolBridge":{"ok":true,"ms":75,...,"hostCalls":1}},"totalMs":216}
```

⇒ 同一脚本在 host（x64 / Node 24.21.0）**216ms**、在设备（arm64 / Node 26.4.0）**529ms**（≈2.4×），
两边同构通过 ⇒ 差异属设备性能量级，不是功能缺失。

## 4. run1（失败样本，保留）

```
libnode.so: OpenSSL configuration error:
1871B5D472000000:error:8000000D:system library:BIO_new_file:Permission denied:
crypto/bio/bss_file.c:67:calling fopen(/data/data/com.termux/files/usr/etc/tls/openssl.cnf, rb)
```

⇒ 该环境下 node 启动即需 `OPENSSL_CONF=/dev/null`（引擎本来就设，`engine_service.dart:296`）。

## 5. 资产侧配套核查（FACT，`pi.tgz` 解包实测）

- 资产含 `node_modules/quickjs-wasi/`（`quickjs.wasm` 637,405 B + 5 个 WASI 扩展 `.so`）与
  `node_modules/@earendil-works/pi-codemode/`（dist 全量）。
- `dist/extensions/index.js:9` 把 codemode 注册为 **builtin**（`replaceable: true`）；
  `dist/extensions/codemode/index.js:5-7` 原文：**"registered inactive. Activate it with `--tools`, the `defaultTools` setting, or `setActiveTools()`"**。
- `CODEMODE_TOOL_NAME = "codemode"`（`dist/extensions/codemode/tool.js:31`）。
- App 走的是 `pi-apk/dist/bundle/cli.js`（`engine_setup.dart:75-76`）⇒ runtime = bundled-node ⇒
  `resolveCodemodeWorkerSpecifier` 解析为 `./codemode-worker.js`；该 chunk **在资产内存在**
  （`dist/bundle/chunks/codemode-worker.js`，74,623 B）⇒ 打包路径完整。
- 激活开关的引擎侧语义（`dist/core/agent-session.js` 反查）：未传 `--tools` 时
  `initialActiveToolNames = configuredDefaultToolNames ?? DEFAULT_TOOL_NAMES`，
  且 `usesDefaultTools = options.tools === undefined && !options.noTools`
  ⇒ **`settings.json` 的 `defaultTools` 里加 `"codemode"` 即激活**；App 目前不传 `--tools`。

## 6. 本探针**未**证明的（不得当结论引用）

- [ ] 端到端：模型经 RPC 调用 `codemode` 工具 → 脚本内再调真实工具（本轮只验运行时与工具桥，无模型参与）。
- [ ] App 侧目前**无法**开启 codemode：`settings_manager.dart:188-201` 的工具开关是**硬编码 8 项**（read/bash/powershell/edit/write/grep/find/ls），
  写 `defaultTools` 时会把列表整体重写 ⇒ 需要代码改动（ISSUE-081 §2）。
- [ ] 真机上「`defaultTools` 含 codemode 时引擎真的把它激活」只在**源码语义**层确认，未做设备级 A/B 回执取证。

## 7. 复现命令（逐字）

```powershell
# 1) 设备侧准备（本目录内容已推送过一次）
adb -s 02888C1205441540 push F:\workspace\pi-u9-probe\device /data/local/tmp/u9probe
# 2) 运行（nativeLibraryDir 见 `adb shell dumpsys package com.pipocket.pipoc | grep legacyNativeLibraryDir`）
adb -s 02888C1205441540 shell "cd /data/local/tmp/u9probe && LD_LIBRARY_PATH=/data/local/tmp/u9probe/libs OPENSSL_CONF=/dev/null HOME=/data/local/tmp/u9probe <nativeLibraryDir>/libnode.so u9_probe.mjs"
```
