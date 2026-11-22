# C2-R4 网络恢复后的本机续作报告

**FACT — 状态：未通过、未关闭。** 本轮证明 Android 候选路线可行，并留下可复核构建和部分模拟器证据；自动集成、诊断、完整矩阵和真机验收尚未完成。不得将本报告、调试 APK 或候选补丁视为发布许可。

## 输入与隔离

**FACT**：在 Windows 本机使用 Desktop Commander，原始 C2/C2-R2/C2-R3/C2-R4 及 lead 输入原有记录未覆盖。六份清单共 569 条校验通过，详见输入校验原始记录。App HEAD 为 `7182ed947b97aba909dd39858d0ac0455b53262f`；基线按共享跟踪内容、W3、W4 v2、lead stable-fixes 顺序在系统临时副本重建。历史记录中的未跟踪文件并非本轮纳入。
**FACT**：网络预检访问 Rust、npm、GitHub 成功；两台真机 ADB 可见。**UNKNOWN**：C3→C2→C4 真机交接尚无可用完成证据，本轮没有在实体设备安装或执行。
**FACT**：只运行 faux provider，未发送真实付费模型请求；未读取或复制真实 auth.json，未修改共享 App 工作树或桌面 .pi。

## ast-grep 构建及 APK

**FACT**：ast-grep 0.51.0 源码 tag 对应 `48b54b3120b70fa9e8cbb40a03bf3bfebe6bf50a`；Rust 1.90.0、Android NDK 28.2.13676358、Android arm64 目标，锁文件 sha256 `57745d9c8d7f072add89f9924d2f68613a0b2a23bed28386f2456818096fb65b`。287 个 registry crate 与 Cargo.lock 校验一致；独立目标目录离线构建两次均成功，ast-grep 二进制均为 sha256 `0343c679206edbd146c12dba75528b11cb5d4fd3177db3aa58f60fa308b43866`。源、锁文件、缓存归档、命令及日志保存在本目录。
**FACT**：产物是 Android AArch64 ELF，使用 Android linker64，依赖 libc/libm/libdl；专用模拟器执行版本与 TypeScript 样本搜索成功。打入 debug APK 后 Gradle 产生的实际 native lib sha256 为 `ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def`，与模拟器已安装文件一致。其 ZIP 压缩条目 9,305,810 字节。
**FACT**：基线 APK 132,369,399 字节、候选 APK 132,369,473 字节，zip 中唯一内容差异为新增 CLI 条目；由于 APK 打包布局及填充，74 字节文件差不代表通用发行包增量。见 `apk-delta.json` 和 `apk-zip-comparison.json`。

## 真正的 Android 进程测试

**FACT**：在专用模拟器中以隔离 debug App 的实际 EngineService 启动 Node/pi/lens，手工布置 App 私有目录 CLI 链接和 TypeScript Language Server；faux provider 明确选择成功后运行。候选 lens 补丁将 Android 受管 JS 入口交给 App Node，R3 实际得到 ast-grep 两处匹配、LSP definition 一处及 references 三处。独立 LSP 协议探针还收到 TS2322。原始事件见 `lens-engine3-events.stdout` 和 `node-capture-protocol2.stdout`。
**FACT**：lens_diagnostics 的同一文件没有得到确认，返回等待预算耗尽；R4 扩展重试只完成激活，后续未完成。tree-sitter 首轮初始化失败，其他 13 项观察与未知项见 `TOOL_MATRIX.md`。不能把直接 LSP 协议探针的诊断当成 lens 诊断通过。
**FACT**：`lens-android-lsp2.patch` 仅是候选补丁；原始 lens index sha256 `59e40189c1b4c00b5bd928ee93f474762b9df8530debca90eb363d5ab2c1749c`，候选 sha256 `26b8546d042ed1673dff4055a2fcfb20d20797e609037f3ed57e91a8b1ba01e7`。补丁检查及 JavaScript 语法检查通过，尚未完成完整回归。CLI 和 LSP 的资产部署及升级生命周期仍为手工夹具，不是产品实现。接口说明见 `C3-INTERFACE.md`。

## 许可证和限制

**FACT**：保存了 ast-grep 源许可、Cargo metadata 清单及可找到的 crate 许可文本；290 个 metadata package 中 35 个目录未发现匹配许可文件，1 个 xtask 未声明许可，这些集合包含开发或非目标依赖。LSP bundle 源映射与 22 个 npm 包的锁定版本源码内容一致，npm tarball 完整性已校验并保留许可材料。
**UNKNOWN**：实际生产依赖闭包及完整第三方分发义务尚未完成审查，不能据此认定可发布。npm 包与 Git tag 的关系有源码匹配支持，但并非完整可重现构建证明。

## 后续要求

1. 完成 App 侧 CLI/LSP 可验证安装、升级、损坏恢复和权限处理，审查与 C3 候选接口的冲突及组合。
2. 调查 R4 重试停滞及 tree-sitter 初始化；在真实 lens 环境确认诊断、标记、预览/实际替换、恢复、其余工具及安全边界和故障注入。
3. 冻结组合并逐项核查产物、许可证及资源消耗；依次取得 C3→C2→C4 交接后，用手机和平板执行完整矩阵。
4. 只有补齐上述证据并按项目流程审核后才能修改 C2 通过状态。

**FACT**：专用模拟器中的 debug App 已卸载，模拟器已退出；清理日志及本轮临时目录状态见 `cleanup-emulator-commands.json`、`cleanup-temp.json` 和 `cleanup-temp-retry.json`。历史交接记录保留不动。
