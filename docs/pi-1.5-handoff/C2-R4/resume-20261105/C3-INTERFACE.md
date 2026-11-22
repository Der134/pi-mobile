# C2 → C3：Android 候选接口与未完成边界

**FACT**：本接口仅在独立 debug APK、API 36 x86_64 模拟器的 arm64 转译环境中验证；手机与平板未实测。原始测试记录为本目录 lens-engine3-events.stdout、lens-engine3-lens-session.stdout、node-capture-node2.stdout 和 app-emu-commands.json。

- **FACT**：App 进程及 EngineService 派生 Node 的设备 UID 为 u0_a216；run-as 探针使用同一 UID，但 SELinux 上下文为 runas_app，不能代表 App 进程上下文。实际路径中的包安装散列与 UID 是每次安装产生的值，不可写死。
- **FACT**：工作区经 App 的本地 /cd 和 WorkspaceManager 切换为 /data/user/0/com.pipocket.pipoc.debug/files/c2r4-project，真实 lens 回读 cwd 等价路径 /data/data/com.pipocket.pipoc.debug/files/c2r4-project。样本和工作区仅属本轮测试。
- **FACT**：Node 是运行时 nativeLibraryDir/libnode.so；EngineService 设置 HOME、PI_CODING_AGENT_DIR、LD_LIBRARY_PATH、TMPDIR 和 PATH。实测 PATH 前缀为 files/bin，node_libs 提供 Node 动态库，TMPDIR 为 App cache。
- **FACT**：候选 CLI 在 debug APK 的 arm64 目录以 libast_grep.so 安装；本轮手工测试将 files/bin/ast-grep 指向该原生文件，并将 lens 受管目录 tools/node_modules/.bin/ast-grep 指向此链接。lens 实际使用受管目录绝对路径完成两处结构搜索。单用裸 ast-grep 经 PATH 在本模拟器返回 255，绝对路径成功。
- **FACT**：受管目录中配置 typescript-language-server 5.3.0 和 TypeScript 5.9.3，分别提供 .bin/typescript-language-server、.bin/tsc；候选 lens 补丁以 process.execPath 执行这两种受管 JS 入口及服务 --stdio，按现有 lens 流程设置 TSSERVER_PATH 并传递初始化路径。实际返回定义和三处引用。
- **UNKNOWN**：上述链接、语言服务与 CLI 资产目前由测试夹具手工准备；App 安装/升级、更新和清理生命周期没有实现或验证。不得将调试包当成正式交付。
- **UNKNOWN**：C3 状态补丁与此完整组合、可信/不可信项目边界、诊断覆盖、tree-sitter、真实设备和其他 13 工具验收未完成。C3 应按已冻结候选、实际 APK/资产哈希复测；不得把本页视为集成通过。
