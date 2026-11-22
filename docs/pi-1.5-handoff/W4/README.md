# W4 交接索引：协议/宿主适配 + 六包 + Android 受控验证（pi 1.5.0）

> **INFERENCE（2026-11-05 补审）**：仅接收为部分实现/隔离集成输入；W4 主功能与协议缺口未关闭。正式安装前须补齐相应实现、关键回归与恢复条件。当前补充补丁和证据边界以 [补审记录](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md) 为准。

日期：2026-11-04/05，Asia/Singapore。本目录是 pi 1.5 升级一期 W4 的交接；执行依据 [派发 v3](../../pi-1.5-dispatch-v3-2026-11-04.md)。结论分类按 AGENTS §5.7。

## 结论（先读）

**INFERENCE**：W4 可作为 **W6-A 一期集成输入**，不是“无缺陷通过”：独立复核初版补丁 2 个 MAJOR 已修复为补丁 **v2**，Lead 已独立复跑补丁应用 / `dart analyze`(0) / 逻辑测试(**62/62**)；其余 20 项 MINOR 与文档残留已登记。**物理手机/平板证据为零**，设备验收一律 **UNVERIFIED/UNKNOWN**，不得称设备通过。

**FACT（硬边界）**：Android 证据全部来自 **模拟器**（AVD w4_e3_20261104，API36 x86_64，ARM64 libnode 经 ndk_translation）与 **debug 包** `com.pipocket.pipoc.debug`（applicationIdSuffix）；正式包/真机/覆盖升级/回滚未验证。

## 交付物与哈希（FACT，2026-11-05 00:4x 采样）

| 交付 | 内容 | 大小 / SHA256 |
|---|---|---|
| [protocol/W4-PROTOCOL.md](protocol/W4-PROTOCOL.md) | 11 项探针 + P-M、1.3→1.5 差异、宿主改动 file 级明细、P0/P1/P2 对账、UNKNOWN/真实错误 | 32,881 B / `fb459d5e…242a88` |
| [protocol/INPUTS.json](protocol/INPUTS.json) / [commands.jsonl](protocol/commands.jsonl) | 绑定/漂移、20 条命令 cwd/exit | 6,061 B / `dddb62e4…ed595d`；5,201 B |
| [protocol/evidence/](protocol/evidence/SHA256.json) | 探针原始 JSON/stdout、引擎树差异、测试/补丁检查、可复现脚本 | 66 文件；SHA256 清单 `2259133a…a5d3b0` |
| [packages/W4-PACKAGES.md](packages/W4-PACKAGES.md) | 六包五格证据、决策 A、W6-A §9 清单 | 40,579 B / `78a208c9…4ab807` |
| [packages/proposals-for-app.md](packages/proposals-for-app.md) | 交 App 宿主的改动需求与判据 | 17,750 B / `13902628…f844fd2` |
| [packages/evidence/](packages/SHA256.json) | 原始帧/日志/完整性/真实 run 夹具 | 85 文件；SHA256 `d641387c…f3e4b` |
| [android/W4-E3.md](android/W4-E3.md) | 模拟器构建/安装/1.5.0 引擎/六包/核心操作/宿主补丁行为/清理 | 30,206 B / `6b7ccdb8…c2275b` |
| [android/INPUTS.json](android/INPUTS.json) | 设备绑定/漂移/构建夹具/APK 哈希/清理 | 12,459 B / `e8614131…f349747` |
| [android/evidence/](android/evidence/evidence-sha256.json) | 截图/uiautomator/logcat/命令/逐文件哈希 | 191 文件 / 10.8 MB |
| [patches/app-proto/app-proto.patch](patches/app-proto/app-proto.patch) | **W6-A 合并输入**：17 文件（9 lib + 5 test + 3 真实 0.84 夹具） | 72,370 B / **`ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`** |
| [patches/app-proto/files/](patches/app-proto/files/SHA256.json) | 17 个改动文件完整副本 | SHA256 清单 `a5e5ddf2…564566` |

独立复核：[W4-review/REVIEW.md](../W4-review/REVIEW.md)（32,274 B / `708b718d…f718f9`，无 BLOCKER；MAJOR 3 / MINOR 20）。Lead 验收与对账：[lead/W4-acceptance.md](../lead/W4-acceptance.md)；Lead 独立复跑：[lead/W4-verify/README.md](../lead/W4-verify/README.md)。

## 关键结论（FACT，桌面/模拟器，非真机）

- pi 1.3.0→1.5.0 的 `rpc-mode.js/jsonl.js/rpc-client.js/rpc-types.js` 逐字节相同 ⇒ 帧格式不变，App 只做语义适配（`setWidget.widgetKey`、dialog `timeout`、ANSI 显示清理、`editorText` 一次性消费）。
- 目标 1.5.0 + W1 固定六包：加载成功、56 条命令（六包 42 / extension-source 44）；`select/confirm/input/editor/cancel`、并发倒序、timeout（引擎 auto-resolve，迟到回执被忽略）、重启在桌面受控环境通过。
- 六包：web-access（受控本地端点/Android 降级面）、rpiv-ask（四类对话框+多选退化+超时/并发）、rpiv-todo（工具+/todos、overlay 方案）、pi-lens（13 工具逐项矩阵、Android 原生缺口 → A 路线）、powerline（协议 no-op 边界、配置写协调、A=信息等价）、subagents 0.84（前台委派、异步快照、失败 run 误判修正）均有证据；无六包源码补丁（A 路线）。
- Android 模拟器（debug）：pi 1.5.0/assetVersion 13 实跑（内嵌 node 实时版本、FGS、PPID）；六包 W1 固定版本入设备（`pi list` exit 0、命令表 56/扩展命令 44、状态帧）；真实包 + 本地 faux（零计费）下 ask select、todo 工具+/todos、subagent guide 通过；补丁 v1 宿主行为（widgetKey 并存/单 key 清除、ANSI 显示清理且原始帧保留、editorText 实时/空串、并发倒序、timeout 无迟到回执）通过。

## 必须知道的风险与 UNKNOWN

- **MAJOR 已处理**：MAJOR-1（提示读错 `path`）与 MAJOR-2（`/curator` 误判）已在补丁 v2 修复；MAJOR-3（用户 `.pi` 配置窗口内被改写（写入进程归属未知））归属 UNKNOWN，W6-A 不得声称“未写用户配置”（详见 [lead/W4-acceptance.md](../lead/W4-acceptance.md) §4）。
- **UNVERIFIED**：物理手机/平板全部；正式包签名/ABI/覆盖安装/升级/回滚/恢复包。
- **UNKNOWN/缺口**：lens Android 原生 ast-grep/LSP 工具、subagents 真实委派与后台 spawn、web-access 真实联网与降级提示设备行为（v2 未设备复测）、powerline 可见主功能；P-Q/P-Q-C/P-Q-S（缺真实授权会话+冻结模型/压缩/响应夹具+usage）、P-I、P-A 500KiB/abort、P-E 独立 SDK 导入、P-C/P-F 部分子项；设备延迟挂载 editorText、cancelAll、迟到点击负向；全进程网络隔离。
- **真实错误（已保留）**：模拟器 2G RAM node 堆 OOM（RAM 3G + `NODE_OPTIONS=--max-old-space-size=1400` 规避）；pi-subagents 在嵌入 Termux libnode 下 `os.tmpdir()` EACCES（`TMPDIR`/`PI_SUBAGENTS_TEMP_ROOT` 规避）——正式包是否默认注入需 W6-A/产品决策；Flutter launcher `.home` 失败改用 gradlew；首轮宿主夹具 select 未点击 cancelled 未归因。

## W6-A 合并顺序（建议）

1. 核对 pipocket HEAD `7182ed9`、W3/W4 输入哈希与本文件；W3：先 `W3-text.patch`（`663b13d1…`）+ 复制候选 `pi.tgz`（`65fb4a06…`）。
2. 应用 **W4 补丁 v2**（`ca4bd775…`）：`git apply --check` → `git apply`；注意仓库/system `core.autocrlf=true`，`files/SHA256.json` 为 LF 归一哈希，字节核对应归一化或 `-c core.autocrlf=false`。
3. 隔离副本先跑 `dart analyze`（期望 0）与 `tools/run-logic-tests.ps1`（期望 62/62），再构建 release；按 AGENTS §5.2 镜像/前台/哈希纪律。
4. 设备：先手机后平板，遵守 AGENTS §5.3 安全门；正式安装前完成同签名、更高 versionCode/assetVersion 恢复包与数据恢复验证；未验证前不得称可回滚。
5. 用 [W4-E3 §10](android/W4-E3.md) 回归清单复核六包主功能、内存/环境补偿、补丁 v2 提示路径与 `/curator` 语义；W4 的模拟器证据不能替代真机验收。
