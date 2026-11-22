# PiPocket v1.3.2 交付证据（源码回源 + 真机）

> 生成 2026-10-11 23:4x。本文件是 `delivery_check` 的 external/text 证据落点。

## A. 交付物

| 项 | 值 |
|---|---|
| APK | `pipocket/releases/pipocket-v1.3.2-arm64-release.apk` · 75,215,110 B |
| sha256 | `E0B26C6ED0374383FF9DC26F9A76635B723912B296FFAFE390915A05700417A4`（releases 与构建镜像 `app-release.apk` 双处同哈希；`zipfile.testzip()` None） |
| APK 内资产 | `assets/flutter_assets/assets/engine/pi.tgz` = 12,080,320 B；`engine_manifest.json` = `{"assetVersion": 10, "piVersion": "1.1.0"}` |
| 版本 | versionName `1.3.2` / versionCode `242`（`app/pubspec.yaml:19`、`app/lib/app_version.dart:11,14`） |
| 闸门 | `dart analyze` → `No issues found!`；`tools/run-logic-tests.ps1` → `逻辑测试：52/52 全部通过` |

## B. 真机（平板 02888C1205441540）

```
adb install -r ... → Success
dumpsys package com.pipocket.pipoc | grep versionName → versionName=1.3.2
dump 判据：含「pi 1.0.4 内建」 = False
          含「（pi 内建）」   = True
          含「自 1.0.4」      = True
          含旧徽标「(1.0.4)」 = False
关于卡 = PiPocket v1.3.2 (242) · pi 1.1.0 · node 26.4.0（内嵌）
收尾：mCurrentFocus 含 com.pipocket.pipoc；Scrim = 0
```

截图（目视复核）：`_scratch/v132-2026-10-11/shots/copy_settings.png`（左栏「MCP 协议生态 · 自 1.0.4」、页内「MCP 服务器（pi 内建）」、左栏底部 `v1.3.2`）、
`_scratch/v132-2026-10-11/shots/copy_about.png`（关于卡版本）。

## C. pi 1.1.0 源码回源（本地只读，`F:\Pi\node_modules\@earendil-works\…`）

| 结论 | 依据（file:line） |
|---|---|
| 工具开关：默认工具集 / `+name,-name` / 混用非法 | `pi-coding-agent/dist/core/settings-manager.js:35`（`DEFAULT_TOOL_NAMES=[read,bash,edit,write]`）、`:37-39`（`isToolModifier`）、`:45-55`（`getToolListError`：混用非法）、`:90-93`（`resolveDefaultTools`） |
| 模型类型枚举（无 decision） | `pi-ai/dist/types.d.ts:966-972`（`ModelTypeMap={chat,image,classifier}`）、`:961-964`（`ClassifierModel{type:"classifier"}`） |
| 分类器调用必须显式传模型 | `pi-ai/dist/models.d.ts:192`；`pi-coding-agent/dist/core/model-runtime.js:553-561` |
| 类型化访问器（库/codemode 面） | `pi-ai/dist/models.d.ts:144-160`；`model-registry.js:81-89`；`extensions/codemode/execute.js:568-580` |
| settings 无分类器默认项 | `settings-manager.js` grep `classifier\|Classifier` = 0 命中 |
| RPC 33 命令无类型化入口 | `dist/modes/rpc/rpc-mode.js` 全部 `case` 标签（`get_available_models` 为 chat-only、`set_model` 为 chat） |
| 用户可见模型列表 = chat-only | `dist/cli/list-models.js:29`（用非限定 `getAvailable()`）；实证 `--list-models` 62 行、0 条分类器 |
| llama.cpp 为内置扩展 | `dist/extensions/index.js`（`builtInExtensions` 含 `llama.cpp` `builtin:true`）；`extensions/llama/provider.js:73-90`（`/v1/systemone`、`llama-cpp-classify`/`typesafe-system-one`） |
| 机制探针：过滤在访问器 | `_scratch/c2-2026-10-11/probe_typed.txt`：`getModelsOfType('classifier')`=1、`getModels()`=1(chat)、`getModel(…分类器)`=undefined |

## D. 残余（未完成，登记在 TODO.md §A24）

- 手机 `3B1647011PA00000` **未装 v1.3.2**：`adb` 返回 `device not found`（设备未连接）⇒ 下次连接补装并复跑文案复核。
- C2 剩余联网探针（真实云端分类器 `getAvailableOfType('classifier')` 可用性）——对 App 无影响（无入口），需联网环境才能测。
