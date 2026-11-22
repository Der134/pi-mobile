# TypeScript 受管工具的版本探测与信任边界

**FACT 事实｜输入**：DS2-R6 `lens-assets.tgz` SHA256 `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7` 中 `package/npm/node_modules/pi-lens/dist/index.js` SHA256 `686c2aa950fabde708be278b8f05a7f66230b12430cc571f6b5a579f804558c9`。带原行号源码摘录见 [TYPESCRIPT-SOURCE-EXCERPTS.json](TYPESCRIPT-SOURCE-EXCERPTS.json)，定位索引见 [TYPESCRIPT-SOURCE-INDEX.json](TYPESCRIPT-SOURCE-INDEX.json)。

**FACT 事实｜实际入口不同**：`TypeScriptServer.spawn` 先处理用户项目的原生 TS7、项目祖先下 `typescript-language-server`，之后才调用 `ensureTool('typescript-language-server')`。`findTsserverPath` 先处理项目候选及 `admitProjectSuppliedTsserver`，之后才调用 `ensureTool('typescript')`。受管候选解析在 `getToolPathResolved`；`getAllToolStatuses` 也直接调用相同的验证函数。`ensureToolResolved` 在重新发现前还可能命中内存或磁盘缓存，因此不同入口的执行次数不能假定相同。

**FACT 事实｜冗余探测**：`verifyToolBinary` 对 Android 受管两个精确 shim 改为执行 `process.execPath <shim> --version`，其余候选沿原逻辑执行。`safeSpawnAsync` 在 Promise executor 中先调用 Node 的 `spawn(...)`，该调用返回后才创建超时计时器；若 spawn 本身同步不返回，计时器无法先启动。现场证据尚不足以证明 7740 对应这一检查。

**FACT 事实｜后续启动**：通过上述检查后，TypeScriptServer 仍要调用 `launchLSP(..., '--stdio')` 并通过 LSP 初始化和诊断；Android 受管服务器以 `process.execPath` 为命令、shim 为参数。`launchLSP` 与 `admitProjectSuppliedTsserver` 包含项目本地、项目代码及信任检查。仅去掉版本探测不会自动消除后续 spawn 或 LSP 初始化中的停滞。

**FACT 事实｜App 校验的实际边界**：App 的 `LensAssets._ensureOnce` 在启动前校验 manifest/归档、原生库及每个已安装资产文件的哈希和受管链接；`LensRuntime.environment` 提供两个受管路径。App 的 RPC 构造将它们展开在用户额外环境之后，单次 CLI 构造也展开 lens 环境。但是验证发生在进程启动之前，扩展与引擎以同一 App UID 运行；环境变量本身可被其他进程或已执行扩展伪造或修改，文件也可能在校验后变更。不能把环境变量称为不可伪造的 App 授权。

**FACT 事实｜不能直接套用现有 package-entry**：`verifyNpmPackageEntry` 检查 shim、manifest 和入口存在且非空，并只要求 manifest version 是非空字符串；它没有把版本与 pinned 值逐项比较，也没有校验 App 清单中的文件哈希。原版本输出还用于 `lastManagedInstallVersion` 的漂移判断。仅将两项改为 `verification: package-entry` 会改变这些保证，不能称为等价。

**INFERENCE 推断｜可行的窄边界**：仅当 Android、由真实加载模块位置和 App 私有支持目录绑定到实际受管根、两个 shim 的精确路径与无链接父链满足约束，且相关工具的 pinned 版本与固定资产内容完整可核验时，可考虑绕过这两个受管候选的 `--version`；验证结果应提供真实 package version 给原漂移逻辑。必须保留项目候选/TS7/PATH/全局候选的原信任和验证链，以及最终 `--stdio` 的权限门。完整 App manifest 包含正在修改的 lens index；把完整 manifest 哈希直接写回 index 会形成自引用，可使用独立的、明确排除 index 自身的工具闭包摘要，或其他可独立证明的 App/native 绑定。该方向尚无实现和 Android 红绿。

**UNKNOWN 未知｜不可忽略的限制**：仅靠 JS、路径和哈希无法防御已在同一 UID/同一进程执行的恶意扩展在检查后修改文件；它们最多在限定的威胁模型和时点证明身份。若受管校验失败，要防止从缓存或 PATH 再次接纳同一被改坏的文件；不得为了它跳过其他路径的真实检测。应明确进程内可信代码、项目不可信代码及竞态的边界，必要时由 Android 侧提供更强隔离或能力证明。

## 可复现判据

1. 固定 R6 资产与原输入：在隔离根重建原 lens 包和宿主，记录 SHA、清单、版本、真实启动入口；分别记录内存缓存、磁盘缓存和冷启动。原版从真实 `TypeScriptServer.spawn`/`getAllToolStatuses` 采集所有 `--version` 与 `--stdio` 启动的命令/返回，不使用类似实现替代。
2. 候选只改变明确的受管分支；在真实应用安装资产通过完整核验后，对两个固定 shim 断言版本子进程次数由实际原版基线变为 0，实际解析路径、真实 package version 和漂移判据保留；随后完成实际 `--stdio`、TS2322 诊断、defer/suppress 与 13 工具原矩阵。
3. 同判据负例：伪造环境指向项目内同名文件、复制正确 shim 但替换入口/依赖、修改版本、路径符号链接/父链替换、原先有效缓存后篡改文件、受管路径出现在 PATH。对每例证明没有被作为已验受管文件放行；同时用无修改的项目本地/全局工具验证原 trust 和 version 检查仍在。
4. 在受控环境于核验和最终启动之间替换文件，记录是否可阻断；无法阻断时保留可观察 TOCTOU，不将其描述为防篡改保证。实际 Android 模拟器及物理设备分别采集 spawn、heartbeat、进程身份、内存与超时，完整保留失败与自然恢复样本。

**FACT 事实**：本轮没有操作设备、读取用户配置或修改产品及旧封存；有价值的未关闭项与窄补丁决策已同步独立实现者。本文件是源码研究，不是兼容或修复验收。
