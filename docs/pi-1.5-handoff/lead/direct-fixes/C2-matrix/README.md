# C2 固定 lens 工具夹具修正

**FACT 事实**：`host-canonical-v2/MATRIX-CHECKS.json` 记录 Windows 隔离真实 pi 1.5.0、固定 lens 4.4.8 候选的 20 项检查；`matrix-rpc.json` 为原始 RPC 帧，`matrix-events.jsonl` 为扩展收到的实际工具事件。模型使用本地 faux；未连接设备，未执行计费调用。固定输入与完整哈希见 `INPUTS.json`。

**FACT 事实**：原夹具把 `[typescript:6133]` 拆成 `tool=typescript/rule=6133`，并提前构造了后续 suppress 参数。新增夹具使用缓存诊断的实际 canonical 身份 `tool=lsp/rule=typescript:6133`，先完成刷新、再按新返回身份构造下一轮 suppress。修正仅在夹具，不修改 lens 产品源码。来源：原 `C2-R5/matrix_faux.ts` 与 `host-canonical-v2/matrix-faux.ts`；原 lens 的 `convertLspDiagnostics`、`applyCachedDispositions`、`createLensDiagnosticMarkTool`。

**FACT 事实**：`host-nonblocking/` 保留旧身份别名实际未过滤的中间实验；`host-canonical/` 保留修正身份但仍预构造旧 suppress 身份的中间实验。它们不能代替最终 `host-canonical-v2/`。

复跑顺序：

1. `python prepare.py`：固定三个归档逐字节哈希后解包到新系统临时目录。只复制 Windows 原生包到本地副本，不改变 Android 资产。
2. `python run-host-matrix.py --canonical`：运行实际固定引擎及工具；每次使用新隔离 lens 状态目录。
3. `python verify-host-matrix.py host-canonical-v2`：验证工具身份和原始 RPC 关联、13 个工具真实输出、AST 预览/实际写入/恢复、冷索引错误和热索引、真实 LSP 诊断及 disposition 后果。
4. `python run-fresh-session.py`：同一个隔离状态目录开启新引擎进程，检验 defer 会话范围及 suppress 持久范围。

Android 复用：

1. 在专用测试工作区放置 `fixture/sample.ts`、`fixture/package.json`、`fixture/tsconfig.json`。
2. 固定最终 Android bundle、Node、CLI 和 App 身份；设置 `C2_MATRIX_ROOT` 为该工作区绝对路径。`PI_LENS_HOME` 必须为本次专用状态根；本夹具会实际写入测试文件和该工作区诊断状态。
3. 把 `fixture/matrix-faux.ts` 放入该隔离 agent 的 extensions；以真实 `--mode rpc --no-session --offline --approve -e <固定lens>` 启动。不要加 `--no-tools`。
4. 保留实际 stdin/stdout JSONL、工具事件、文件初始/终态哈希及每阶段时间；等到 `fixture_final`，不能把没有输出、冷索引或未确认的诊断计为成功。
5. `fixture/matrix-faux.ts` 会在实际真实 TS6133 确认后动态生成标记参数；Android 上原生 CLI、语言服务器、调用成功与资源数据均须重新取证。

**UNKNOWN 未知**：本目录不证明 Android 13 工具、最终 App、手机/平板或全部辅助扫描器通过；需要最终 bundle 绑定的 Android 实跑。Windows 实验中 typos 未应答，完整诊断结论仍不得写“清洁”。

**FACT 事实**：`GRAMMAR-PROVENANCE.json` 中 bash/yaml 两个 override 的官方 npm 归档完整性及候选 WASM 字节均匹配，并保存对应原 LICENSE。`GRAMMAR-MAP.json` 把 12 个语法文件映射到固定发布来源；其余 10 个的字节证据明确链回旧归档证据，新增取得固定 gitHead 的 build/lock。来源映射不等于法律审核。

**UNKNOWN 未知**：其余 10 个底层语法源码包的原版权文本未在本轮补齐；后续官方入口连接出现 TLS EOF，原始错误见 `grammar-base-retrieval.stderr.log`。需要重新取得 lock 固定的 9 个源码包原版权文本，不得用通用 MIT 模板替代。
