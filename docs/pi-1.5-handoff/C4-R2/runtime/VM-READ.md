# 读取已运行 debug App 的命令缓存

**FACT**：本机 Node 24 已有内建 WebSocket；`read-vm-cache.cjs` 无第三方依赖，已做 Node 语法检查。脚本尚未连接 VM 或设备，实际 evaluate 能否完成仍待 root 运行。

1. Root 对本轮已授权的 debug App 获取当前主 PID；对该 PID 拉取历史 logcat，或在 fresh launch 后立即读取其历史日志，寻找实际 Dart VM service URI。保留原始日志、PID、APK身份和发现时刻；不要使用别的 App 或旧 PID 的 URI。
2. 本机 Flutter SDK 的 `android_device.dart:823-841` 实际使用 `getLogReader(includePastLogs:true)` 与 LogScanningVMServiceDiscoveryForAttach，再交 ProtocolDiscovery.vmService。当前没有找到可据此提供的 ACTION_DISCOVER 广播 action/receiver；不发送猜测广播。
3. Root 将实际 URI 的设备端口做本机 ADB forward，保留 URI 原认证路径。只替换为转发后的本机 host/port；本工具接受 HTTP 或 WS 形式并追加 `/ws`。端口转发和后续释放均由 root 记录，本脚本不执行 ADB。
4. 运行以下命令，输出必须使用新文件名，保留每次实际失败：

```text
node docs/pi-1.5-handoff/C4-R2/runtime/read-vm-cache.cjs "<转发后的实际VM URI>" "<新的本轮输出JSON绝对路径>" <debug-App实际PID>
```

**FACT**：脚本先 getVM 并强制核对期望 PID，再 getIsolate，找到实际 `package:pipocket/engine_service.dart` Library 后求值固定表达式 `jsonEncode(EngineService.instance.piCommands)`。它不调用 refreshCommands/start，不建立 Flutter HotRunner、不热重载，不另起 Node/pi 引擎。返回长 String 时用 getObject(offset,count) 读完整 UTF-16 单元并核长度；输出原始请求/响应及解析后的全部命令条目，未保存 URI。

**FACT**：标准 `flutter attach` 路径在本机 `run_hot.dart:254/267` 默认 needsFullRestart=true，连接后 `:288` 建 DevFS、`:311` 更新 DevFS，所以本次缓存读取直接使用既有 VM Service。读取原数据不需要这些操作。

**UNKNOWN**：若 VM 返回 RPC 113、ErrorRef、Sentinel、库不存在、PID不匹配或字符串过期，脚本以 UNKNOWN 输出并退出 1；这些不是插件缺失的证据。没有成功取得该 App 的完整命令列表时，不把预期路径当 actual sourceInfo.path，也不自动 attach/刷新/重启来“补齐”数据。当前 R2 powerline-only 夹具本来没有部署 web-access。

## 113 后的既有对象读取

**FACT**：root 的 `web-device/commands-loaded.json` 已保留 PID 24316 的实际 113：`No compilation service available; cannot evaluate from source.`。此文件未改。按 root 新指令准备 `read-vm-objects.cjs`，仅允许 getVM/getIsolate/getObject，未执行任何 VM 连接。

```text
node docs/pi-1.5-handoff/C4-R2/runtime/read-vm-objects.cjs "<现有VM转发URI>" "<新的commands-objects.json绝对路径>" <实际debug-App-PID>
```

**FACT**：final-v2 EngineService 的 singleton 为静态字段 `instance`（engine_service.dart:81），piCommands 为实例字段（:399）。本机 vm_service 15.2.0 定义 Library.classes、Class.fields、Field.staticValue（:4363）、BoundField.decl/name/value（:2720）、Instance.fields/elements/associations（:5300起）。脚本按这些引用只读遍历，不调用 App getter/方法，不求值或初始化字段；未初始化/已回收的 Sentinel 直接保留 UNKNOWN。List/Map/String 分页后检查完整长度。

**UNKNOWN**：对象遍历目前只通过 Node 语法检查；能否从该实际 VM 获得完整命令表仍由 root 执行。它不依赖编译器、attach、DevFS、热重载或另一个引擎，不能将它的准备视为已有实际 sourceInfo.path。

**FACT**：首版实际完成 38 个只读请求后，被本地“reference ID 必须相等”判据拒绝；原完整协议保留在 `web-device/commands-objects.json`，首版源码保留为 `read-vm-objects.before-stability.cjs`。同一 EngineService 请求引用在两次返回中得到不同 response ID，但 singleton 的 hash 相同；piCommands 两次引用 ID 不同，hash 都是 0、长度均 15。该原始记录未读取第二份完整内容或 commandsVersion 的值，不能据此反称缓存已经稳定。

**INFERENCE**：原判据把 VM 引用编号当作稳定对象身份，可能造成误拒；这不等于已经证明缓存未变化。当前修订以 commandsVersion 原始 `_value` 前/后/末三次、完整 List/Map 内容双读、长度和可用的非零 hash 共同守卫，任何不一致仍 UNKNOWN。完整旧/新 SHA 和观察依据在 `read-vm-objects-stability-review.json`；修订目前只做语法检查，root 必须用新输出文件实际运行。

**FACT**：相关本机 SDK 源码读取身份：android_device.dart SHA `f78241c6e9d88217f67bbe85a3eca995abe3db3ce3393cbe19867756088ad720`；device_vm_service_discovery_for_attach.dart SHA `5751d89108db0e58b266bfe815d6dfb79cab7c2c4647a5d2fad73de304e97bd4`；run_hot.dart SHA `a42200d528a3aaaeac8824bcc59af34f763af78cd86be7d9697e3d8100461a8c`。协议可行性来自本机已装 vm_service 15.2.0 的 evaluate/getVM/getIsolate/getObject 定义；当前设备执行结果仍未知。
