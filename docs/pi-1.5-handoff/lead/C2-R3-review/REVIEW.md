# C2-R3 leader 复核与实际 LSP 补证（2026-11-05）

**INFERENCE｜C2 仍不关闭，但不应继续只重建基线。** C2-R3没有Android产物；本轮leader已取得并验证真实Windows LSP与离线复跑包。后续应复用这些材料，在通过环境检查的执行会话完成原生构建与Android验证。依据如下；Android平台差异仍可能推翻可用性判断。

## 原交付与环境

**FACT**：C2-R3修订前63项文件长度/哈希全部一致，见input-check.json；原报告中“未运行真实LSP”是C2-R3当时的事实，未修改其历史记录。

**FACT**：本轮leader原生ADB/Git/curl/npm预检全部退出0，见preflight/commands.json及各原始输出；手机和平板均列为device，官方tag/安装器入口/npm版本元数据可取得。未进行设备安装或输入操作。C2-R3/preflight-002的失败仍保留，未据leader成功改写。

**UNKNOWN**：原worker执行环境无法访问ADB/DNS的根因；当前缺同时点的执行配置对照。换模型不构成访问恢复证据，只有新环境实际检查可证明对应入口可用。继续同样的失败环境重复基线构建不能关闭Android缺口。

## 本轮直接完成的修复与验证

**FACT**：从官方npm取得typescript-language-server 5.3.0与typescript 5.9.3，在独立系统临时目录安装测试依赖，关闭安装脚本，使用独立npm配置/缓存，未改全局环境或App依赖。npm-install.json记录退出0，锁文件在offline-lsp/package-lock.json。

**FACT**：原lsp_probe.cjs真实启动服务器，并收到正确的定义与三处引用，但最终超时退出1：服务端URI为file:///c%3A/...，客户端为file:///C:/...，原脚本按字符串比较而误判；initialize未声明textDocument.publishDiagnostics，固定服务器源码将diagnosticsSupport置为false，所以没有诊断通知。证据为lsp-original/protocol.jsonl、result.json，以及固定服务器lib/cli.mjs的initialize能力处理。

**FACT**：已直接修正C2-R3/lsp_probe.cjs：按解码后的文件路径比较URI、声明publishDiagnostics能力、仅在完整完成时返回成功。没有修改真实服务器、样本的已知错误或预期定义/引用。原脚本逐字节存before/。

**FACT**：修正后运行退出0，definition=true、references=3、ts2322=true，真实服务器确认使用TypeScript 5.9.3。见lsp-fixed-command.json及lsp-fixed/原始JSONL；这是真实LSP进程与stdio协议，超过旧compiler API探针的证据范围，但不是Android或lens工具调用。

**FACT**：再次从官方tarball URL下载两包，按锁文件各自sha512完整性值独立校验，并保存SHA256、来源和大小至offline-lsp/PACKAGES.json。两包共4,879,101字节；附包自带LICENSE/ThirdPartyNoticeText（存在者）。新目录只用这些归档包解压，无npm安装/下载，运行同一探针再次退出0；见offline-replay-command.json及lsp-offline-replay/。replay-lsp.py可复跑此路径。

**UNKNOWN**：分发许可证完整闭包，尤其服务器打包进单个文件的第三方代码及其通知要求，尚需C2逐项核对；顶层Apache-2.0声明、许可证文件和npm只有两包不代表全部分发义务已审完。未将本归档包加入App或APK。

## 后续执行边界

- **UNKNOWN**：ast-grep Android arm64 CLI、Rust/Android target和crate离线闭包仍缺实际构建；需在允许取得这些输入的环境固定版本、校验和构建。
- **UNKNOWN**：Android实际LSP启动、lens发现链、13工具、真实诊断defer/suppress、ABI/PATH/权限及体积内存仍缺。宿主LSP通过不替代这些项目。
- **UNKNOWN**：C2-R3首次预检默认临时目录清理状态，缺确切路径与当前存在状态。本轮没有猜路径删除；这次记录是权限错误，不冒充自动审批拒绝。其已清理的基线副本也不等于首次目录已清理。
- **FACT**：本轮自己的临时目录只在证据归档后清理并回读，结果见cleanup.json；不碰C1/C3被拒绝删除的目录。

**INFERENCE（派发建议）**：继续使用ChatGPT gpt-6.1-terra、xhigh；关键前置是实际执行权限和工具可访问性，不需再次升级模型档位。DeepSeek v4.1 flash 1017可复核依赖与许可证材料，深度思考开启（若提供）。此为任务分配判断，非模型性能实测。

**FACT（复盘）**：Windows文件URI需按路径语义比较；LSP诊断须协商相应能力；node --check只能证明语法。已用真实失败→真实成功→离线解包重跑验证修复，现有项目“亲手运行/不得伪报通过”规则已覆盖，不新增永久规则。
