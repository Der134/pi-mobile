# C2 本地实际工具及来源修正交接

**FACT 事实**：本轮未修改共享 App、原 C2 报告或候选 lens 产品文件，未使用 ADB/设备、未访问真实凭证、未调用付费模型。新工作仅在本目录及 `temporary-root.json` 登记的新系统临时目录。固定输入完整哈希见 `INPUTS.json`。

**FACT 事实**：固定 lens 候选 index 为 `922fb95ae85540eaeaf8afc0eac00f9fdfc8c7dbd3e98a9618b6069cdf73dcb3`。在 Windows 真实 pi 1.5.0 的 RPC 模式中运行原 13 工具，本地 faux 只替代模型输出；实际工具、Node、LSP、语法文件、索引和文件读写均执行真实实现。仅为 Windows 加入原固定 npm 归档中的 Windows ast-grep 原生包，未改变 Android 归档。来源：`prepare.py`、`run-host-matrix.py`、`host-canonical-v2/host-matrix-command.json`。

**FACT 事实**：最终 20/20 项结果判据通过：原始 RPC 与工具事件按调用 ID 关联；13 工具均有真实非错误结果；函数体读取及内部行 enclosing、1 个导出、真实定义位置、2 处 AST 搜索、2 处替换预览和实际写入、4 项 outline、alpha 索引和热 project graph 均有实物结果。冷 project graph 明确先返回错误，等待 20 秒后重试成功，该冷错误已保留。来源：`host-canonical-v2/MATRIX-CHECKS.json`、`matrix-events.jsonl`、`matrix-rpc.json`。

**FACT 事实**：纠正了旧夹具的两处身份/时序问题：`[typescript:6133]` 使用完整 rule `typescript:6133` 和缓存面实际 tool `lsp`；刷新完成后才生成下一轮 suppress，防止提前复制旧身份。原函数外 `read_enclosing` 改用本样本函数内部第 2 行。新夹具将真实 TS6133 分别 defer/suppress，诊断提示实际从 3→2→1；真实 TS2322 阻塞错误始终保留。替换及 suppress 实际写入后均恢复初始字节。来源：`fixture-correction.patch`、最终 20 项检查。`host-nonblocking/` 与 `host-canonical/` 明确保留中间未闭合实验，不作为最终结果。

**FACT 事实**：同一隔离 lens 状态目录开启全新真实引擎进程，7/7 项状态边界检查通过：defer 的 answer 提示重现，suppress 的 first 提示保持隐藏，提示数量回到 2，TS2322 阻塞错误保留，TypeScript 确认 1 个文件，两个进程均正常退出。来源：`host-canonical-v2/FRESH-SESSION-CHECKS.json`、`fresh-rpc.json`。

**FACT 事实**：bash/yaml 与 `tree-sitter-wasms@0.1.13` 的差异来自固定 lens 自己的两个明确 override：`tree-sitter-bash@0.25.1` 和 `@tree-sitter-grammars/tree-sitter-yaml@0.7.1`。本轮官方 npm metadata 和精确归档的 sha512 integrity 均匹配，候选 WASM 与归档中字节相同，原 LICENSE 已保存，不能替换为通用模板。来源：固定 `lens-index.reference.js` 的 `GRAMMAR_SOURCE_OVERRIDES`；`GRAMMAR-PROVENANCE.json`；`grammar-sources/`。

**FACT 事实**：已取得 `tree-sitter-wasms@0.1.13` 发布 metadata 指定的 gitHead `3e88dc9e36b4e8bf752ce53bea61e4b67282a2bb` 对应 build/lock。剩余 10 个当前 WASM 的哈希逐项与已归档官方发布匹配记录一致，并按固定 lock 映射到 9 个源包版本，详见 `GRAMMAR-MAP.json`。这里明确是旧归档证据链复核，不冒充本轮重新下载、重建了 10 个 WASM。

**UNKNOWN 未知**：全部结果仅证明上述 Windows 固定候选的本地路径。Android 最终 bundle 的原生 CLI、Node/LSP、13 工具、手机/平板、真实界面和资源边界需要最终产物绑定的设备实跑；本目录 `fixture/` 与 `README.md` 已提供可复用输入和判据。不得把本地成功填入 Android 通过。

**UNKNOWN 未知**：typos 辅助扫描未应答；所有诊断原始 details 均保留 `lspFilesPartiallyCovered=1`。完整辅助扫描、所有诊断器和“清洁”结论未验证，不以主 TypeScript 有返回推定全部扫描通过。

**UNKNOWN 未知**：10 个基础 WASM 的底层源码包版权文本尚未补齐，本轮后半段 urllib、curl、MCP fetch 均遇到 TLS handshake EOF。重取精确源包的命令和原始错误见 `grammar-base-provenance.py`、`grammar-base-retrieval.json`、`grammar-base-retrieval.stderr.log`。本轮来源映射及两个 override 原许可并不代表完整许可或法律审核。

**INFERENCE 推断**：原矩阵中“未见输出”及“标记返回成功”不足以证明工具或会话状态，本次更正夹具可减少同类误判；推导依据是中间实验虽无工具错误，但实际提示未下降。若最终 Android 的缓存/诊断格式不同，应按实际公开身份调整并重新取证，不能直接沿用数值。

**FACT 事实**：复用经验已落入本交接 README 的具体步骤：动态身份要在实际刷新结束后再生成；blocking 保留属于已存在设计，不可拿它单独证明 defer 过滤。无需新增永久规则，项目已存在“现象不等于归因”和“回源验证”约束。本轮没有修改单一进度源，交 leader 统一汇总。

**FACT 事实**：夹具补丁在仅含原始 LF 文件的隔离目录中先 check 再 apply，退出均为 0；补丁应用结果与归档的实际运行夹具逐字节相同，完整 SHA256 为 `6e526cc86252e9a8f5488b4879bdb4e28d971de10d35ad05f9187b652e6157df`。来源：`fixture-patch-check.json`。

**FACT 事实**：自动审批在执行前拒绝删除本轮新建系统临时根，理由为 `blocked by policy`。随后只读 `Test-Path` 返回 True，目录保留；没有重试、换方式、改名或拆分删除，旧被拒临时根未触碰。来源：`CLEANUP.json`。
