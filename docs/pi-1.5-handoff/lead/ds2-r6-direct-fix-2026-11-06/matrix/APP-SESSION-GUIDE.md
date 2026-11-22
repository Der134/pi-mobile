# DS2 原始矩阵与 mark 夹具：新调试包中的会话入口

**FACT 事实**：本文件依据只读源码与 R6 材料整理；本轮没有操作设备，步骤是交设备执行方使用的复核条件，不能作为实际通过证据。原始工具与夹具身份见 `checks/FIXTURE-IDENTITIES.json`。

## 先区分两条用例

- **FACT 事实｜P9 原矩阵**：`F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/ds6/fixture/matrix-faux.ts`，SHA256 `ff9b68785e6dcc1f3543f9702d824a1dca6b0047b916c861c82cd450b47de725`。`session_start` 不预激活；开始后第一条调用 `pi_lens_activate_tools`，用于观察运行中激活和后续回合。此文件成功选到测试模型后 6 秒调度第一条测试消息。
- **FACT 事实｜P10 mark 补证**：本轮将 R6 遗留的精确字节保存为 `fixtures/mark-late.ts`，SHA256 `ab29ef72bc63670e1f64be48b5ac87b312ea64711c04f5faff4f9c49628f73cf`。此夹具在 `session_start` 预激活工具并等待真实 composer 消息；它用于 mark、不能替代 P9 原矩阵。
- **FACT 事实**：二者都在扩展内部调用 `createFauxCore`，注册 provider `ds6faux` 和 model `ds6-model`，并以 `streamSimple` 提供合成结果；源码使用 `127.0.0.1:0` 和固定 `dummy` 测试值。无须启动外部 faux HTTP 服务器或读取用户凭据。会话必须看到 `model_selected.data.ok == true`，不能仅凭 provider 已注册推断模型被选中。

## 前置和初始化

1. **FACT 事实｜边界**：深度测试依赖 `run-as` 和调试包私有数据，使用独立、可证明归属的 debug 包；先核对本次设备、前台包、截图尺寸、安装的 APK 哈希及 `versionCode`、签名身份。不能把 R6 APK、其他 APK 或其资产哈希当作本次实测。
2. **FACT 事实｜资产**：先通过 App 自身页面完成引擎资产安装，并核对本次资产与 lens 资产的哈希及 marker。R6 已知设置曾包含 `npm:pi-lens@4.4.8` 和 `diagCompactFrames: true`（源码 `D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/engine-setup.py`）；它直接覆盖测试包配置，不能用于共享正式包。实际执行方应在自有调试包用产品允许的配置入口启用固定版 pi-lens，并确认扩展实际加载；不要为寻找配置读取用户凭据。**UNKNOWN 未知**：新包的 pi-lens 安装是否已存在，须以新包实际资源/加载证据判断，不能据 R6 的旧状态推断。
3. **FACT 事实｜新工作区**：新建只属于本次测试的空工作区，核实 canonical 路径、所有者及可写性；放入同目录的 `sample.ts`、`sample.initial.ts`、`tsconfig.json`、`package.json`，来源均为上面 `DS2-R2/ds6/fixture/`。前两者各为 215 B、SHA256 `d68fa6883a3d683bd59304d82c787270756f04fc1a1c3637bed0eadec553e7d6`；`tsconfig.json` 的 SHA256 为 `1228ecc4f7b38d9bbd2439b4c6cc51091df22c50f05ce8b4110a1fa53e178e89`，必须含 `noUnusedLocals: true`。逐文件推送/写入成功和设备端字节哈希均要核验。
4. **FACT 事实｜标识**：工作区另写本次唯一的 `run-id.txt`、`run-nonce.txt` 和 `series-id.txt`；每轮独立唯一值，读回确认。两个 fixture 均以 `DS6_PROJECT_ROOT` 或进程 cwd 寻找这些文件，缺 run id/nonce 时在模块初始化直接 `process.exit(3)`。事件默认追加到同工作区 `device-events.jsonl`，每轮使用新的空目录，避免旧行混入；务必持续保全原始字节。
5. **FACT 事实｜工作区入口**：通过 App 的工作区选择或 `/cd` 进入该工作区，验证 App 显示的路径、引擎实际 cwd 与工作区 realpath 一致；如出现针对自有工作区的信任提示，在前台与归属核验后按实际界面处理。fixture 的 `session_start` 直接要求 `fs.realpathSync(ctx.cwd) == fs.realpathSync(root)` 且 `ctx.isProjectTrusted()` 为真，否则记录 `blocked` 并返回。R6 通过 `/cd` 的证据只证明 R6 当时的包，不证明新包。
6. **FACT 事实｜隔离加载**：在引擎停止且已保存当前受控状态后，将相应 fixture 的原始字节放到该调试包的 `files/pihome/extensions/` 之下一个本轮独占、事先不存在的 `.ts` 文件；回读哈希，禁止覆盖既有扩展。两次用例分别执行，不能同时加载两个注册同名 `ds6faux` 的夹具。停止后切换新夹具必须保留上一轮原始输出和精确归属，再以新身份启动；不要运行 R6 的 `install-fixture.py` 或 `fixture-run.py`，它们覆盖固定路径、复用旧设备和证据目录。
7. **FACT 事实｜真实会话**：经 App 页面启动引擎并新建项目会话，记录进程 pid、starttime、命令、uid、session id、包/APK/fixture/工作区哈希、事件与界面。`fixture_start` 在模块加载时写入，此时 `trusted:false` 是初始化标记；判断项目是否受信应看之后 `session_start.data.trusted` 和实际 cwd。确认 `model_selected` 后再进入相应用例。每次页面点击须先获取新树并校验前台和截图尺寸。

## P9 原矩阵验收

- **FACT 事实**：原始扩展自行触发开局，不能补插 `pre_activation`；第一轮会对受控 `sample.ts` 执行一次 `ast_grep_replace` 的 `apply=true`。须对照原数组完整保存每次 `tool_result`、`phase_end`、`isError`、请求参数及写入前后哈希，并验证后续回合确实继续，不能以出现 `fixture_final` 替代。
- **FACT 事实**：这个原始 fixture 的 `agent_end` 只有 phase 5 才写入 `sample.initial.ts` 并记录 `restored`。当 phase 1 未取得 identity 时，它直接走末尾 `fixture_final` 分支，可能残留 phase 0 对文件的修改；源码没有针对意外中止的 finally 恢复。失败或超时后先保存原始状态和失败证据，再由执行方仅对本轮受控工作区的样本恢复并校验，不得把外部人工恢复说成 fixture 自身的 finally 恢复。
- **UNKNOWN 未知**：原缺口还要求真实中止/异常场景的 finally 恢复，当前源 fixture 本身没有该实现；需要在保留原样本的前提下设计并运行有区分力的独立故障/恢复验证，不能仅靠正常恢复填平此条件。

## P10 mark 验收

- **FACT 事实**：`mark-late.ts` 记录 `await_user_message` 后等待真实 composer 输入。执行方必须在本次前台、新鲜 UI 树和截图尺寸有效时输入短测试消息，重新读取唯一聚焦输入框且与预期逐字一致后才发送；错误输入则停止，不以盲点或固定次数退格清空用户内容。
- **FACT 事实**：测试流程为 diagnostics → 已确认的 `[typescript:6133]` identity → defer → diagnostics → suppress → diagnostics → restore → diagnostics。每个 `lens_diagnostic_mark` 的 `tool_result` 与 `disposition` 用 callId 关联；defer 前后字节一致，suppress 应有实际注释写入与后续真实诊断变化，最终 `restored.sha256`、`fixture_final.sampleSha256` 与起始样本哈希逐项相等。异常、无服务、未确认文件或缺 identity 不得当零问题。
- **FACT 事实**：夹具最多重试诊断 10 次；无 identity 时会自行恢复并写 `blocked:no-identity` 以及 `fixture_final`。该终态是未通过，不能只查到 final 或相等哈希便判绿。`file_state.commentPresent`、最终原始样本和会话日志也需对照。

## 事件保全与清理

**FACT 事实**：R6 多条历史事件流的 run_id 和 nonce 重复；此次应另绑定唯一轮次、fixture 哈希、进程代、会话 id 与采集时刻，不将不同运行拼接。每次从设备读取必须检查退出码，立即将原始字节写到新文件并双读校验；`tools/evidence_gate.py` 可作为宿主辅助，不能替代设备采集、前台真实性或原始矩阵判定。

**FACT 事实**：只清理已核对归属的本轮扩展、工作区与设备测试数据，并复读扩展目录回到原状态。若生命周期、标识、读取或恢复未完成，则保留失败材料并标记 UNKNOWN；不得因为清理或重跑覆盖旧证据。
