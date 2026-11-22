# C3-R3 依赖与组合

**FACT** 主组合从 C3-R2/local-continuation/candidate-source.zip 的已校验 591 个文件继续；该归档对应共享 App HEAD、W3、W4 v2、stable、C3 status、C1 v1 和 leader guard，见其 candidate-before.json、commands.jsonl 和本轮逆向存在性检查。C1-R2 产品及测试补丁均先 check 后 apply，七个目标文件字节完全一致。未重复应用 dialog-route。

**FACT** 主组合 pubspec.lock SHA256 fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54，离线 pub get 使用 --enforce-lockfile，行尾标准化内容一致并恢复原始字节。package_graph SHA256 9846820fc6c2923071300b4b9b09a154091ce4fbf84d9cda4414dec33105df2c，与 C1-R2/flutter-package-graph-input.json 相同；package_config 实际哈希见 package_config.json.sha256。工具链路径、版本和完整可执行文件哈希见 toolchains.json。

**FACT** 主 APK 不含 startup-candidate 或 startup-retry-experimental；隔离实验顺序为主组合 → startup-candidate.patch → startup-retry-experimental.patch，两者 check/apply 各退出 0。实验静态分析和运行时测试与 APK 的主组合分列，不能说主 APK 已有该修复。

**UNKNOWN** C2-R4 的 Android CLI/LSP 环境路径、TSSERVER_PATH、ABI 与权限仍未验收；其 c3-interface.json 对 C3 status 补丁仅作哈希对账，不构成运行兼容证明。需 C2 实际交付并由 EngineService 环境接口对齐。

**FACT** 最终组合在上述锁与 C1-R2 基础上增加输入区产品/测试补丁；最终归档及 APK 哈希见 final-ui/candidate-archive.json、final-ui/apk-binding.json。实验启动补丁未包含在最终主 APK；诊断 APK 另有 trace-only.patch 与编译定义。
