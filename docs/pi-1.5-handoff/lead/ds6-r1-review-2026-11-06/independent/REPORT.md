# DS6 R1 独立复核与采集模板小修

**INFERENCE 推断**：DS6 R1 可按阶段 A 文档/证据返工范围接收；没有据此关闭真实采集、业务功能或设备验收。依据为下列独立双读与回源结果；本轮未发任何 ADB 命令。

**FACT 事实**：`INDEPENDENT-REVIEW.json` 独立重算 R0 36/36、R1 62/62、DS-R-05 20/20 受清单文件，两遍全部匹配且无未列文件。R1 共 63 文件，包含清单自身；R1 清单 SHA256 为 `7d35b2d3d5f94b79a2e3eafd08e105bccc7a39a83b30602a5ee0427fbbbc9c67`。DS-R-05 清单 SHA256 为 `aa5197d3080cdc7bba39097ecc6575f1c595ed00af94ac056df2c0817e765097`。

**FACT 事实**：13 个归档引用全部回源匹配；5 份真实旧 layout 都为 3 窗口/43 节点，其中 PiPocket 4、APPLICATION 合计 5。51 脚本树复算为 `c46e7190039f01b7c6b847e01c2d8bb6b2487c625f1860bbd81d760f7dfc5fb5`；13 个 R3b tests 复算为 `f1132e05cf585c854324dee2e12657e3050bbd5d365410ee2375b61715bcac04`。R1 操作日志 15 个 stdout/stderr 引用逐字节匹配，旧清理路径当前不存在（仅只读检查）。

**FACT 事实**：DS-R-05 P3-02 的 `argv` 占位符仍在，但 R1 的 `OPERATIONS.jsonl` 最后一条 `detail` 已有精确任务根、77 文件、792251 逻辑字节与 `absenceReread=true`；“结构化字段缺失”不应重述为当前事实。完整命令并不能由这些字段逆推，原占位符仍按历史缺口保留。

## 新发现与已做的小修

**FACT 事实**：原 `templates/collect-preflight.py` 的括号正确，节点数 `>=8` 对全部锚点分支有效；本复核不提出“导航分支绕过节点门”的 finding。

**FACT 事实**：原模板 101–107 行混计所有 APPLICATION 窗口，未证明精确目标包；前台只有采样、没有断言。116/120 行抓屏两次；截图失败与尺寸不符不参与 126–129 行的 gate。`oldGateControlledCounterexample` 使用明确标注的受控输入，真实旧 gate 在外国前台与截图失败时仍返回 true。这是诊断模板的问题，R1 未运行该模板，不归因为已发生的设备假通过。

**FACT 事实**：小修另存 `collect-preflight.py` 与 `collect-preflight.patch`，未改封存原件。新模板需要显式 `--package`；前后焦点精确包名；原生 XML 按 `package` 精确筛选并要求 >=8、composer、发送、至少两导航标签；AndroidCLI 原格式没有包字段，因此只作为 UNKNOWN ownership 的对照采集，不伪造精确包证据。截图只抓一次二进制，核 PNG 分块 CRC/终止与实际尺寸，所有命令和截图绑定同 nonce。输出最多为 `MACHINE_READY_VISUAL_PENDING`，实际目视另行完成；Dart SemanticsOwner 明确保留 UNKNOWN。该准备门不替代 DS3 业务卡片/生命周期判据。

**FACT 事实**：`review.py` 实跑 11 个受控 gate 场景、3 个焦点解析场景、4 个损坏 PNG 拒绝；原始 PNG 验为 3200×2136，5 份真实旧低节点 layout 保持不通过。`test-main.py` 对真实候选 `main()` 的受控 I/O 跑 5 场景：待目视就绪 exit0、外国前台前/后、截图失败、layout 缺失均 exit4；前台首门拒绝时仅执行两条模拟查询，后续采集为零；其余每场景只发一次模拟二进制截图。所有这些均为 OFFLINE_SIMULATED，不是 Android 运行证据。

**FACT 事实**：补丁对原模板严格 `git apply --check` 后 `apply` 均退出 0，后像逐字节一致（`MAIN-AND-PATCH-CHECK.json`）。前像 SHA256 `d52776e924e42b6894df37a6d3061805bd568575a94a52d3ce2296909937a3d4`；候选后像 `eef48123fbc32592e0cc47acc28835dadeb38808fceabeece0c90f65538300be`；补丁 `4c69e8f9d93d163e113be5e9420aab4d9be032b82897e5f888972e05cc79bdd7`。

## 复跑与剩余条件

执行 `Run-Review.cmd` 可重做只读哈希/离线 gate 复核。实际 `main()` 和补丁重放入口为 `Use-ProjectTemp.cmd python -X utf8 -B <本目录>/test-main.py`，会创建唯一自有 D 根；不得无故重复运行制造留存。

**UNKNOWN 未知**：真实平板当前前台/包归属、原生 XML 是否给出完整包属性/锚点、截图目视、Dart 语义桥与 `/probe-state` 往返未由本复核取得，需 leader 后续真实采集。R1 平板可见性仅是归档时点事实，本复核没有实时确认。最终同包/恢复配对/手机矩阵仍缺各自设备证据。

**FACT 事实**：自有离线测试根的清理入口被 PowerShell 数字签名策略拒绝，删除未执行；该根 133 文件/690273 逻辑字节仍保留。见 `CLEANUP.json` 与 `cleanup-rejection.transcript.txt`；未修改策略、未另换方式重试。其余目录未操作。

**INFERENCE 推断**：可复用教训是诊断脚本必须把前台、截图成功和归属纳入返回门，且“已采集”与“已目视”分开。现有 AGENTS §5.3 已覆盖这些原则，本轮无需再扩充规则或长期记忆。
