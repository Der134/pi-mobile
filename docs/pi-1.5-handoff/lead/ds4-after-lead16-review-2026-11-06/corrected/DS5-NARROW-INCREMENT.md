# DS5 窄增量与按包回归清单（只基于 16 组合）

**FACT**：DS4-after-lead16 对共享源码/资产没有任何产品改动；唯一共同源码输入仍是 FINAL16/candidate-source.zip（7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659）。本文件只说明 DS5 在 16 基础上打包/合并时必须保持什么、以及按包回归什么。

## 1. 必须保持的资产身份
- pi.tgz = 0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505（assetVersion 16 / pi 1.5.0，24/42 六包树在 npm 内）。
- npm.tgz = cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866：npm CLI 11.19.0 的 2406 个 CLI 成员保持，六包固定在 npm/pipocket-extensions（14879 成员），总成员 17286；六包不得放入 npm/node_modules 覆盖 CLI 的依赖；只使用 npm/pipocket-extensions/node_modules。
- powerline 最终 index.ts = ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973；它同时含 C4 RPC 出口与 DS1 共同 writer 锁。不得退回原版 17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd，也不得只用 C4 单补丁后像（缺共同锁）。
- engine_manifest.json = 31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，解析 16/1.5.0；不能只改 manifest 不重打资产。
- App RPC/CLI 两条 env 都传 PIPOCKET_BUNDLED_PACKAGES_ROOT=<support>/npm/pipocket-extensions/node_modules；Android 选包策略保持独立 lens 优先、用户显式选择受保护。

## 2. 本轮窄增量（给 DS5 的合并内容）
- 产品补丁：无。不要合并本目录的 tests/fixtures（它们是证据/宿主实验，不是产品代码）。
- 若 DS5 需要新增索引，只能登记 DS4 证据文件与其哈希，不得把 checks/ 加入 App assets。
- schema 外部 meta 注册表仍是 UNKNOWN 接口缺口：DS5 不要为它加支持、不要自动取远程 schema、不要新增编辑器；等 leader 对 P10 最小方案的决定。

## 3. 按包回归（同一 16 资产，主机即可）
- 加载/注册：六包单独加载各 exit 0、stderr 空；新增工具/命令数 = web-access 5/4、ask 1/0、todo 1/1、lens 13/9、powerline 0/9、subagents 4/19；全量 34/44。判据 = 24/42 只是注册，不是功能通过（见 FEATURES.json）。
- powerline：重跑六场景（queue-stash、widgets-off、state、queue-boundaries/restart、disabled、原版红例），PASS 标准 = P4-powerline-matrix.json 的 21 项 checks 全真；原版红例必须仍 exit 1/0 弹层。
- web-access：P7 14 项 checks 全真（受控本地三工具 + 无凭证 IANA + openai 无凭证失败保留 + web-activity 0 帧 + /websearch 边界）。
- ask/todo：P8 21 项 checks 全真（3 ask 调用、4 todo CRUD、四类协议、并发、timeout、entry_appended）。
- npm 双闭包：P1 全绿（版本、成员数、CLI 可运行、依赖闭包、六包版本、powerline 哈希/锁与 RPC 标记）。
- App 门禁：dart analyze = No issues found；accepted C4 组件测试 2 文件 + 自产往返测试 2 文件 + 真实帧解析测试 1 文件全绿；44 路径复核 44/44 且 14 文档行一致。
- 配置写者：P9 的 mcp 锁定交错全轮双侧存活、无锁对照丢更新；models.json/engine_args.json 保持单写者（不要加锁、不要另造 writer）；如需改共同写入口先走 DS1 接口。
- schema：pi-schema 包 50 个文件与 schema-nine-fix 的 after 哈希逐字节一致（继承 4213 包级证据）；但原九项≠本轮 CLI11，且真实消费者无法传 registry；不要对外宣称“全部 JSON Schema 规范通过”。

## 4. 重打后的强制复跑
- 任何 pi.tgz/npm.tgz/App 资产字节变化 → 重跑 P1/P2/P4/P7/P8/P10 并重新冻结后像哈希；CSV 声明里不能引用旧哈希。
- 只改 manifest 或只改未使用 dist 文件 = 无效（本轮已用真实 CLI/RPC 入口验证）。
- 设备矩阵仍归 DS6；DS5 完成打包/合并后交 DS6 同包复测，不能拿主机结果替代设备结论。

## leader复审补注

**FACT**：本轮leader已在实际bundled CLI独立复跑P2/P4/P7/P8和真实App桥接；原未打包入口证据保留，不串算。schema产品接口由DS4下一轮按复审SCHEMA-DECISION.md实施，DS5只接窄增量、重建真实bundle并按改变后的字节重冻结，不直接将试验shim合入。
