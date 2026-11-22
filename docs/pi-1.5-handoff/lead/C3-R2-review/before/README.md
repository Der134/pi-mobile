# C3-R2 阶段性交接

**FACT**：结论与未关闭条件见 `REPORT.md`；依赖见 `DEPENDENCIES.md`；变更基线见 `CHANGED_FILES.md`；逐项 SHA256 见 `SHA256.json`。本目录不能作为正式升级批准。

**FACT**：`prepare.py` 需在同一项目布局且 App HEAD 不漂移、跟踪文件无变化时运行，会创建新的系统临时隔离仓。该脚本在当前交接目录写日志，重跑前应先复制本目录保存已有日志。`inventory.py` 生成候选逐文件哈希。

**FACT**：依赖准备需保证 baseline lock 不改变并生成隔离 app 的 `.dart_tool/package_config.json`。本机离线解析在登记 active_roots 时退出 66；处理该限制后可在隔离 App 执行 `rerun-checks.ps1`，它会等待完整逻辑套件结束并记录退出码，不因资产耗时提前终止。`copy-flutter.py` 和 `run-runtime.ps1` 尝试在临时 SDK 中运行宿主 runtime；本轮还须可用的本机回环连接。

**FACT**：运行 `rerun-faux.ps1 -Mode foreground`、`-Mode complete`、`-Mode stop` 会分别创建新的 case 目录，加载本地 faux 和固定包；已有同名 case 目录时拒绝覆盖。测试完成后查看各自 tool、summary 和完整 run，尤其 stop 的终止记录；各用例原始版本及本轮结果保留在本目录。

**FACT**：`build-debug.ps1` 需要先按 `mirror.log` 方式建立新隔离镜像、准备已固定资产和 SDK/Gradle 的离线依赖；它只构建 debug。遇到失败不得复制旧 APK。成功后仍须检查 `Built build`、APK 身份与 SHA256，且逐设备验证；本轮尚未达到该状态。

**UNKNOWN**：本轮没有能力凭本交接重现 Android 真机用例，因为没有构建成功的最终 APK，ADB daemon 不可用；设备相关步骤须满足 `REPORT.md` 的关闭条件。
