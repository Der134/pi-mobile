# 实际 bundle 入口修复

**FACT**：本交付直接重建实际启动入口的完整 bundle，未改共享 `pipocket`、root 的隔离引擎、manifest 或 tgz。`bundle-runtime.zip` 只含 `dist/bundle/` 的 82 个文件；完整旧/新成员集合与每个文件的 SHA256 在 `BUNDLE-DELIVERY.json`。归档 SHA256 为 `4ed0c6e8a767530557bf95d282849bff146ac2d628827c1872138ba019aa1832`，2,199,192 B，ZIP 完整性和逐成员回读均通过。最终资产必须用这个集合整体替换旧 bundle 集合，不能保留旧 chunks。依据：`package-bundle.py`、`BUNDLE-DELIVERY.json`。

**FACT**：实际入口为 `package.json` 的 `bin.pi=dist/bundle/cli.js` → `cli-runtime.js` → 独立 chunks。旧 bundle 复制了设置、凭证、MCP 和 schema 实现；仅修改普通模块或 `node_modules/pi-schema` 不会更新旧 chunks。原主入口实跑证明了三个锁红例和五个 schema 用例差异。依据：`CLI-red.json`、`SCHEMA-MAIN-CLI-red.json` 与原始帧。

**FACT**：源码来自固定官方归档 `C1-R4/archives/pi-official.tgz`，SHA256 `1015146ce05a9219a0256861013633b10609668c6d14187fc8f47f540befaea3`，提交 `f9a26365568127461c47a07a37dcb42c140a3ac5`。官方脚本完整保存在 `official-build-coding-agent-bundle.mjs`；适配版本仅调整已安装运行包路径、现存 esbuild 路径、归档 OAuth 源与记录构建输入，不改变 bundle 配置、懒加载、工作线程和外部依赖校验。没有添加第三方依赖，没有正则替换 minified 产物。依据：`INPUTS.json` 的逐项适配与哈希、两个脚本。

**FACT**：构建使用现存 esbuild 0.28.2，从当前已修运行模块与 schema14 的实际 `node_modules` 生成。构建实际消费 2,759 个输入，其中 43 个 `pi-schema` 文件；四个最终修复模块的绝对来源、完整前后 SHA256，以及所有构建输入 SHA256 均在 `BUILD.json`，构建关联在 `BUILD-METAFILES.json`。设置后像 SHA256 `a9ea96ba987c10a3e78e8c5f664f22609e353188371e8072673cd503e7720e21`，凭证后像 SHA256 `09c4d43f34175c8fec443bc1be81840d74b48dff165c63924d1d7e3ac948e0f7`。同一构建入口第二次生成的 82 文件全部逐字节一致。依据：`BUILD.json`、`REBUILD-REPLAY.json`。

**FACT**：真实 `dist/bundle/cli.js` 的四项检查全绿：包管理包装参数回归、首次建设置与实际 App helper 并发时保留 App 字段、MCP 在实际 App 持锁时拒写且释放后成功、缺失凭证文件在 App 持锁时不建空文件且 RPC `get_state/get_commands` 成功。三项锁行为原入口均有独立红记录；参数回归原入口已经通过，不宣称新增修复。检查只在自建系统临时目录写入，使用真实 App helper 和真实文件锁；Node 文件接口钩子只控制并发时序与观察调用，不替换产品方法。依据：`CLI-red.json`、`CLI-green.json`、原始 stdout/stderr。

**FACT**：真实主入口 schema 消费 11 项既有 `schema-nine-fix/runtime-check.mjs` 用例，发出 97 条协议帧、两次本地 faux 响应。有效工具按原参数/整数转换预期执行，无效工具不执行。原入口的 content 0/2/3/4 与跨 draft 参数 6 共五项不符；新入口 11 项全符。两轮均直接使用真实 bundle，未改其代码。钩子拒绝 socket/fetch，未触发网络阻断；未使用设备、用户凭证或真实模型。依据：`SCHEMA-MAIN-CLI*.json`、`schema-main-cli*.stdout`、`run-cli-schema.py`。

**UNKNOWN**：Windows 不能证明 Android 的 lens 路由、设备性能或最终 APK。构建输入包含 `PIPOCKET_LENS_PACKAGE_ROOT` 和 Android `pi-lens 4.4.8` 路由；本轮没有伪造 `process.platform`。设备需在最终 tgz 解包后，观察实际 `get_commands`/诊断的 lens `sourceInfo.path` 对应受管 4.4.8 根、工具可用且不启动 npm 安装，才能验收。注册外部 meta-schema 的三类既有完整套件条件不是 11 项主入口用例的覆盖声明；本轮只证明对应实际修复文件被构建消费，既有完整套件证据仍须按其输入身份引用。

耐久复建：`python reproduce-from-archive.py` 只用封存 schema14 tgz、本交付 `input-modules/` 四模块后像、已归档官方/适配脚本与现存 esbuild，不依赖 root 或原构建 TEMP。`ARCHIVE-REPRODUCE.json` 记录独立复建的 82 输出全部逐字节一致；随后已对该独立引擎再次跑完四项 CLI 检查和 11 项 schema 检查，全绿。复建后可将其 `engine` 作为第二参数传给 `run-cli-schema.py`，或作为 `green` 后的参数传给 `run-cli-probes.py`。检查用的 `actual-app-settings-helper.cjs` 是实际 App 程序原文提取，来源哈希见 `APP-HELPER-SOURCE.json`。本交付两个自有 TEMP 的收尾另见 `CLEANUP.json`。真实最终资产还须由 root 重新解包后运行。

**FACT**：首轮 Windows `--import` 使用文件路径而非 URI，以及首次 faux API 身份不一致，均属于检查入口错误，原日志保存在 `HARNESS-FIRST-*`，已修正后重跑。复盘结论是：必须从实际 launcher 验证，模块后像与单模块测试不足以证明内联副本已更新；现有 AGENTS 的真实入口及回源规则已经覆盖本教训，未新增永久规则。

**FACT**：自动审批拒绝了两个自有 TEMP 的清理操作，返回 `blocked by policy`；命令没有启动，未删除、未换工具或方法重试，两个目录保留。交付归档不受影响。依据：`CLEANUP.json` 与工具拒绝记录。
