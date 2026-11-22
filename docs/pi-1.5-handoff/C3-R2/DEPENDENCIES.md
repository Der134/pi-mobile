# 锁文件与工具链

**FACT**：共享 `pipocket/app/pubspec.lock` 的 SHA256 为 `fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54`；C3 `pubspec-tested.lock` 为 `450f6994334decba6e52328eafff7553b2fdc2f73f0988b449e4d4c666286083`。两文件归一化 CRLF→LF 后逐字节一致：共享锁 14783 字节、0 个 CRLF；C3 锁 15289 字节、506 个 CRLF。没有发现版本解析差异。`pubspec-baseline.lock` 为本轮最终检查使用的共享锁逐字节副本。

**FACT**：Dart 3.13.4、Flutter 3.47.5、Windows Node v24.21.0；固定 npm 归档 SHA256 `44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5`，归档内 `pi-subagents` 的 package.json 为 0.84.0，SHA256 `4b21949cde90593cebdfed55c760707be7c54da092ec93a5cdfc8357325c8304`；上游文件在 `upstream/`。引擎资产和 W4 补丁完整哈希见 `input-hashes.json`。

**FACT**：离线 `dart pub get --enforce-lockfile` 解析完成并生成 package_config 后，向共享 Pub 缓存登记 active_roots 被拒绝，退出 66；依赖包内容从既有缓存只读，之后将锁恢复为共享锁原始 LF 字节，测试期间未改版本或源码（`dart-pub-cache.log`、`candidate-files-before.json`、`candidate-files.json`）。受此限制，不能把依赖准备步骤表述为完整成功。运行 runtime 时另复制 Flutter SDK 的必要部分至本轮系统临时目录，原 SDK 的锁文件无法由本会话写入。

**UNKNOWN**：新机器需要先在可写的独立 Pub 缓存、可连接的本机回环测试环境准备依赖，使用 `--enforce-lockfile` 验证并重跑；本轮没有交付新的锁文件语义变更。
