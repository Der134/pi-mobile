# DS2-R6 资产组合与会话路径修复

**FACT 事实**：固定 FINAL16 ZIP SHA256 为 `7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`。独立解包后，六个 DS2-R6 产品补丁、三个测试补丁逐项执行 `git apply --check` 和 `git apply`，结果均为零；各前像、后像与交付逐字节一致。命令、完整哈希及原始输出见 [RESULTS.json](RESULTS.json)。

**FACT 事实**：lens v4 tgz SHA256 为 `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`，清单 SHA256 为 `7ed6719dbde0bfde3afdd9ec29e0ae6ebf928f39fa2077cb39c5d1d5ebd0b94d`。压缩包 1691 个常规文件与清单全部逐成员匹配，包含 15 个 `notices/` 成员；路径、重复项和链接检查通过。[RESULTS.json](RESULTS.json) 列出所有 notice 的完整哈希。这里只核实分发文件和清单，不重新宣称全包许可法务审核通过。

**FACT 事实**：DS2 调试 APK 的五个引擎资产及三个 arm64 原生库与以上隔离源码资产一致；调试 kernel SHA256 为 `6fe72b9b9d0ead6f1e532570750bab23a3f6cde25077917b66910119415881ed`，含五处 `engineHeapNodeOptions` 标记。此比较不构成 kernel 与全部源码逐字节绑定或构建可复现的证明。[RESULTS.json](RESULTS.json)

**FACT 事实**：DS4 固定 ZIP 的 82 个运行成员与 DS5 临时 asset17 中相应成员逐字节一致，映射和完整资产哈希见 [RESULTS.json](RESULTS.json)。本审计并未将 asset17 安装到 DS2 源码树，不把它作为最终版本；需要由合并者验证最终组合及版本分配。

## 修复

**FACT 事实**：R6 将 `<support>/pihome/sessions` 整体传入 `canonicalizeOwnedPath`。对隔离测试目录创建 Windows junction 后，真实 `WorkspaceManager.sessionsRoot()` 接受被重定向的 pihome 和 sessions；真实 `SessionManager.importSessionFile()` 也未按原安全要求拒绝。三个真实 Flutter 测试在 R6 原前像独立失败，原始输出见 [RED-GREEN.json](RED-GREEN.json)。测试路径均属于本任务，不涉及用户文件。

**FACT 事实**：增量修复只解析由系统提供的 support 路径，再以原有 `canonicalNoLinks` 检查其下 `pihome/sessions`；导入入口复用 `WorkspaceManager.sessionsRoot()`。系统 support 别名、已存在普通目录与尚未创建的目录仍可用；pihome 或 sessions 的 junction 被拒绝，导入测试中外部目录保持为空。相同三个 Flutter 测试在修复后 3/3 通过。[RED-GREEN.json](RED-GREEN.json)

**FACT 事实**：产品补丁 [owned-sessions-fix.patch](owned-sessions-fix.patch) SHA256 `e728f1b241d01de3d7c445461cb07a17d64a573a31c556d0fe5c66aadde7f393`；测试补丁 [owned-sessions-test.patch](owned-sessions-test.patch) SHA256 `48df51c51945a01baa6c06b5c84c010c527d8e1937e375a17d9b2f8061bca676`。两个补丁均独立完成 check/apply 和逐字节后像校验，分别见 [RED-GREEN.json](RED-GREEN.json) 与 [TEST-PATCH-CHECK.json](TEST-PATCH-CHECK.json)。

**FACT 事实**：在修补后隔离树运行 `dart analyze` 为 `No issues found!`；项目原有 `data_safety_test.dart` 19/19 通过，`safe_owned_paths_test.dart` 通过。[ANALYZE.json](ANALYZE.json)、[REGRESSIONS.json](REGRESSIONS.json)。测试复用 leader 既有 D 盘 pub-cache 的 package configuration，原树与该树 `pubspec.yaml` 和 `pubspec.lock` 哈希相同；本轮未重新解析依赖。

## 合并与剩余条件

1. 以 FINAL16 为基线，逐项 check/apply R6 的六个产品补丁，替换 R6 lens v4 资产并核查完整哈希。
2. 以 R6 后像为前像，check/apply 本产品补丁；按需另行 check/apply 测试补丁，运行 `flutter test --no-pub test/runtime/owned_sessions_security_test.dart --reporter expanded`。
3. 将其他已接收增量与最终资产合并后，重新执行完整静态、逻辑、运行、构建和设备门；不要把本测试替代它们。

**UNKNOWN 未知**：Android 系统路径、两台真实设备上的兼容性和导入真实 pi 会话的端到端运行，均需在最终 APK 上实测；本测试使用项目现有可控引擎夹具，不能证明模型和网络行为。R6 丢失的事件不能通过此审计恢复。12/13 工具、P9 原夹具、资源测量和最终签名/恢复仍按各自原始关闭条件处理。DS4 测试的按字节继承不构成最终组合实际运行结果。

**FACT 事实**：本任务所有修改限于独立 D 盘副本及本交付目录；没有操作设备、读取凭证、修改共享 App 仓库或既有封存。一次开头对 `CHANGED_FILES.json` 的只读 PowerShell 查询未经 D 盘入口启动；该命令仅输出固定报告，未创建临时文件，之后所有实际命令经 `Use-ProjectTemp.cmd`。任务根和清理状态见 [CLEANUP.json](CLEANUP.json)。
