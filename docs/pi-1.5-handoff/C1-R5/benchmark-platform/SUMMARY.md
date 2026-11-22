# 子包交接

**FACT**：schema-007 的官方入口在 Windows 实际执行 1 次（size 路径失败，退出 1），随后在真实 WSL Linux x64 原样执行 1 次，六阶段完整成功、退出 0。Linux wall 4:41.87，time 最大常驻集 706728 KiB；完整原始比较 JSON、两平台失败/成功日志、机器、原锁及 SHA 已保留。来源：`BENCHMARK.md`、`RESULT.json`、`linux-official-result.json`、原始日志。

**INFERENCE**：建议 schema-007 → FACT_LOCAL，只关闭“固定官方比较入口可实际运行”的本地范围；不代表规范全过、普遍更快或全局复杂度。pi-schema 的官方 benchmark 规范比较仍是 4204/4213（core 2222/2223），9 个已知差异不另重跑、不反转成规范通过。若完整六阶段结果或输入绑定失败，应撤销该建议。来源：`RESULT.json`、`linux-official-result.json`。

**UNKNOWN**：033/038 的实际 ARM32/macOS 输出仍缺，owner 保留 C1、C1 / macOS执行者。`PLATFORM-TASKS.md` 已交固定 Node / pi-apk、60 秒外层、fd/rg、真实 PID/PPID/PGID、告警、下载尝试、sentinel 与后代空态判据；目标平台执行次数 0。

**FACT**：两平台各 2949 个原始源码文件与固定归档匹配；Linux 按原锁安装 71 包，5532 个依赖文件有逐文件 SHA。没有 App/引擎产品改动、App analyze 或完整逻辑重跑。来源：`*-source-verify.json`、`linux-dependency-install.json`、`linux-dependency-files.json`、`RESULT.json`。

**FACT**：清理前 80 文件双次 SHA 核验通过。Windows 本轮临时根删除被自动审批审查在 CreateProcess 阶段拒绝，原因为 blocked by policy，删除进程未启动、复读仍存在，没有换方式重试。Linux 本轮根清理脚本退出 1、没有成功标记，随后只读复查根已不存在；删除归因保持 UNKNOWN。旧审批拒绝目录未触碰。来源：`PRE-CLEANUP-VERIFY.json`、`CLEANUP.json`、`WINDOWS-CLEANUP.json`、`linux-cleanup-reread.stdout`。
