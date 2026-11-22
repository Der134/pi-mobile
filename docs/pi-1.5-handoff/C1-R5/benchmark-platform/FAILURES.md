# 本子任务失败与边界

**FACT**：首次安装命令在工作区执行 `npm --prefix <fixed source> ci --workspace packages/schema ...`，npm 12.2.0 返回 `No workspaces found`。已保留 `npm-ci.command.json`、stdout/stderr 及 debug；改成真正进入固定源码根执行同一 workspace 安装后退出 0。没有更换依赖版本或根工作区的库。

**FACT**：首次安装清单检查将 workspace symlink 当成外部包，因其锁条目没有直接 `version` 而触发断言；工具输出为 `AssertionError`，没有产品异常。现改为跟随原锁 `link/resolved` 到 workspace 包声明，70 项安装版本均匹配，见 `freeze-inputs.py` 与 `dependency-install.json`。一次生成 rg 伴随脚本的 PowerShell 引号解析也失败，没有执行该脚本；随后直接写入并检查仅工具名差异。

**FACT**：Windows 官方 benchmark 完整入口真实执行一次、退出 1、耗时 378.356 秒；conformance、speed、no-eval、setup、memory 已输出，size 阶段 esbuild 报 `Could not resolve "/C:/.../packages/schema/src/index.ts"`。完整命令和错误堆栈保留在 `official-benchmark.command.json`、stdout/stderr。未改固定源码以掩盖失败。

**FACT**：Windows 的 `suite.ts` 使用原生 `path.relative()`，相对路径含反斜杠；`conformance.ts` 按 `/` 检测 optional/format 并分组，实际输出因此逐文件标 core，并漏传格式检查函数。Windows 这份输出不能充当正确的规范分区统计。证据：实际 stdout；固定 `upstream/packages/schema/test/suite.ts:32`、`bench/conformance.ts:17-20,32`。`size.ts:9` 直接取 URL.pathname 是上述 Windows 路径反例的来源。

**FACT**：随后在同一固定源码/原锁上，用真实 WSL Linux x64 和固定官方 Node 24.21.0 启动官方入口一次；该次适用平台复跑仍保留 Windows 失败。没有独立重跑 9 条已知差异；比较入口自带规范统计，规范差异与速度/设置/内存/体积结果分列。最终是否完成及计数见 `RESULT.json`。

**INFERENCE**：这两个 Windows 可移植性问题属于官方 benchmark/测试夹具边界，不能由此推成 App 移动迁移新增缺陷；依据是失败在固定 test/bench 与路径分组入口，且两份源码逐文件匹配固定归档。如果最终 App 在自己的消费入口也出现同根路径错误，需另保留产品红例判断。

**INFERENCE（复盘）**：现有 AGENTS 的固定输入、回源、保留真实失败和禁止扩大需求规则足够。本轮不新增永久规则；固定包及 App 源码修改 0，新增 App analyze / 完整逻辑运行 0。外部平台脚本只做语法检查，不把准备完成当真实平台通过。
