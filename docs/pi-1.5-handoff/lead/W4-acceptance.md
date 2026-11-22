# W4 复核结论与 Lead 验收记录

> **INFERENCE（2026-11-05 补审）**：仅接收为部分实现/隔离集成输入；W4 主功能与协议缺口未关闭。正式安装前须补齐相应实现、关键回归与恢复条件。当前补充补丁和证据边界以 [补审记录](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/W4-followup/REVIEW.md) 为准。

日期：2026-11-05（Asia/Singapore）。范围：W4 三个 worker 交接（协议/宿主、六包、Android 受控验证）的独立复核、缺陷处置、最终补丁状态与 W6-A 移交边界。本文件不替代 worker 交接与 [W4-review/REVIEW.md](../W4-review/REVIEW.md)。

## 1. 结论

**INFERENCE（Lead 验收）**：W4 可作为 **W6-A 一期集成输入**，但**不是“无缺陷通过”**：独立复核初版补丁 2 个 MAJOR 已修复为补丁 v2 并重新验证；其余 20 项 MINOR 与文档级残留已登记，交 W6-A 合并时顺手修/记录。物理手机/平板证据为零，设备验收仍是 **UNVERIFIED**。

**FACT**：W4 三份交接齐备（W4-PROTOCOL、W4-PACKAGES + proposals-for-app、W4-E3）；补丁 v2 `ca4bd775…` 对 pipocket HEAD `7182ed9` `git apply --check` 退出 0；Lead 独立隔离副本 `dart analyze` 0、`tools/run-logic-tests.ps1` **62/62**、17 文件与 `files/` 副本归一后一致；两仓库跟踪文件修改 0（根 14 条为既有他人改动）。证据见 [lead/W4-verify](../W4-verify/README.md)。

## 2. 独立复核（w4-review）与外部审核替代声明

- **FACT**：w4-review（fresh 上下文、未参与实现）完成回源审核：[REVIEW.md](../W4-review/REVIEW.md)（32,274 B / `708b718d…f718f9`），并独立重跑 analyze（0）与 logic（62/62），证据 [W4-review/evidence](../W4-review/evidence/)。结论：无 BLOCKER；MAJOR 3 / MINOR 20。
- **FACT**：派发 v3 要求“ChatGPT 负责独立审核”。本会话尝试 `subagent_codex` 作为 ChatGPT 家族外部审核，**产品错误失败（product-error，无产出）**；因此实际独立审核由 fresh 上下文的 `w4-review`（DeepSeek）完成。**不冒充**已获得 ChatGPT 审核；W6-A/后续如需外部模型审核应另派。

## 3. MAJOR 处置

| 编号 | 复核结论 | 处置 | 状态 |
|---|---|---|---|
| MAJOR-1 | web-access Android 提示用 `hitCmd[path]`，真实 `get_commands` 只有 `sourceInfo.path` ⇒ 提示永不触发；测试用自造顶层 path 夹具 | w4-proto 补丁 v2：`commandPathOf()` 读 `sourceInfo.path`（顶层兜底）；测试改为真实条目契约（12 断言） | **已修复并 Lead 复核** |
| MAJOR-2 | `/curator` 被误当浏览器降级项；源码 index.ts:2573-2613 只切 workflow 配置，W4-PACKAGES 判定正确、W1:108 过度外推 | 补丁 v2：hint 只保留 `/websearch`，`/curator` 返回 null；报告/测试/注释同步 | **已修复并 Lead 复核** |
| MAJOR-3 | 用户 `.pi/agent/models.json` 作用域证据自相矛盾（W4-PACKAGES 记 22:48:57 改写；incident 23:35 写近 120min 修改=0） | w4-pack 更正为“W1 十个 guard 内容 MATCH；models.json/mcp.json 在窗口内被改写（写入进程归属未知）、归属 UNKNOWN；不得声称 W4 未写用户配置、也不得归因 W4”；Lead 复核见 §4 | **文档已更正；归属 UNKNOWN 保留** |

**FACT**：v2 只修改 `chat_page.dart` 的路径读取、`local_commands.dart` 的 `/curator` 语义与相关测试/文档；E3 已测宿主行为（widgetKey/ANSI/editorText/并发/timeout）不受影响，但 **v2 设备未复测**，交 W6-A 正式包回归。

## 4. 用户桌面 `.pi` 配置变更对账（MAJOR-3）

**FACT（文件时间线；写入进程归属 UNKNOWN）**：`C:/Users/12648/.pi/agent/models.json` Creation/LastWrite 依次为 22:48:57（91,214 B）→ 23:48:59 → 00:20:54（116,952 B）；`mcp.json` 00:18:46（380 B）被改；`extensions/magpie.ts` 被原子重写但内容哈希仍 = W1 guard `8aac4270…`。**W1 的 10 个 guard 文件内容哈希全部 MATCH**（settings.json、npm package.json/package-lock.json、magpie.ts、六包 package.json）。
**UNKNOWN**：上述外部写入的进程归属（不排除用户桌面 pi/magpie 工具、其他并发会话或用户手改）；本会话 W4 三个 worker 均提供隔离 env 证据并否认触碰；Lead 未读取/复制其内容。**W6-A 不得声称“未写用户配置”**，也不得归因 W4。
**INFERENCE**：22:48:57 与 23:48:59 相差约 1 小时、00:20:54 模型数变化，指向周期性/外部工具同步，而非 W4 单次命令；但缺少进程审计，保持 UNKNOWN。

## 5. 最终交付索引（FACT）

| 交付 | 路径 | 大小 / SHA256 |
|---|---|---|
| 协议与宿主报告 | [protocol/W4-PROTOCOL.md](../W4/protocol/W4-PROTOCOL.md) | 32,881 B / `fb459d5e…242a88` |
| 协议输入/命令/证据清单 | [protocol/INPUTS.json](../W4/protocol/INPUTS.json)、[commands.jsonl](../W4/protocol/commands.jsonl)、[evidence/SHA256.json](../W4/protocol/evidence/SHA256.json) | 6,061 B / `dddb62e4…ed595d`；5,201 B；10,615 B / `2259133a…a5d3b0` |
| 六包报告/建议/输入 | [packages/W4-PACKAGES.md](../W4/packages/W4-PACKAGES.md)、[proposals-for-app.md](../W4/packages/proposals-for-app.md)、[INPUTS.json](../W4/packages/INPUTS.json) | 40,579 B / `78a208c9…4ab807`；17,750 B / `13902628…f844fd2`；9,496 B / `d8bc95da…db3d90` |
| Android 受控验证 | [android/W4-E3.md](../W4/android/W4-E3.md)、[INPUTS.json](../W4/android/INPUTS.json) | 30,206 B / `6b7ccdb8…c2275b`；12,459 B / `e8614131…f349747` |
| 宿主补丁 v2（W6-A 合并输入） | [patches/app-proto/app-proto.patch](../W4/patches/app-proto/app-proto.patch) | 72,370 B / **`ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282`** |
| 补丁改动文件副本 | [patches/app-proto/files/](../W4/patches/app-proto/files/SHA256.json) | 17 文件 / SHA256.json `a5e5ddf2…564566` |
| 独立复核 | [W4-review/REVIEW.md](../W4-review/REVIEW.md) | 32,274 B / `708b718d…f718f9` |

## 6. 残留与 W6-A 移交

- **MINOR（复核 20 项）**：文档数字/引用/探针覆盖清单为主；w4-proto 已顺手修 P-H 3→2、P-A/P-E/P-C/P-F UNKNOWN 补列、探针脚本归档与 evidence SHA256、p-e 检测口径；其余（如 async_runs status-only completed 判据、并发非顶层弹层 timeout 边缘）交 W6-A 合并时修/记录。
- **设备/正式包**：全部 UNVERIFIED（本机无物理设备）；W6-A 需合并 W3 资产 + W4 补丁、构建正式包、准备同签名更高 versionCode 恢复包并验证数据恢复；复核 E3 §10 回归清单（含 3G RAM/OOM、NODE_OPTIONS/TMPDIR 正式策略、lens 原生/subagents 真实委派/web-access 联网/powerline 可见功能）。
- **W5 第二期**：未开始；输入仍为 W2 研究 + W6-A 一期集成结果，按派发 v3 阶段 A 先验证候选。
