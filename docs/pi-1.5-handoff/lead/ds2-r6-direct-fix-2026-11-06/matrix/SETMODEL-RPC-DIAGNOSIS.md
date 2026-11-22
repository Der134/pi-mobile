# DS2 原矩阵启动与 RPC 超时：只读回源

**FACT 事实**：本轮原始事件 `matrix-raw/1793971963405654200-ecb7761291894d7fa12fb2182d70e15a.jsonl` 记录 fixture_start、可信 session_start、PID 6707 和 starttime 105103；主会话报告随后 `get_state` 超时。未看到 model_selected、blocked 或 error。仅靠两条事件不能证明 setModel 被调用。

**FACT 事实**：独立校验本轮 APK SHA256 为 `25f6b7bd047765c1693a44f8766127e29e7109f57a5b83f497a4f61dfc8ed2bc`；包内 pi.tgz SHA256 为 `0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505`，lens-assets.tgz SHA256 为 `6e8572ae5f5bcd0bba8027850065b17dc374e0b175b5c4d17ed064d61125d9b7`。来源与源码摘要见 `checks/SETMODEL-SOURCE.json`、`checks/SETMODEL-RPC-TRACE-v2.json`、`checks/LENS-SESSION-START.txt`。

## 运行链路

**FACT 事实**：原 matrix fixture 先同步写 session_start，之后才调用两次 `fs.realpathSync`、检查可信状态并注册六秒定时器；定时回调依次查模型、await `pi.setModel`、写 model_selected。卡在回调注册前、定时回调开始前、setModel 内或事件写入时，均可造成当前现象。

**FACT 事实**：引擎 `rpc-mode.js:289` 先 `await rebindSession()`；该函数于 230 行 await `session.bindExtensions`。`agent-session.js:2698–2700` 等待完整的 session_start 扩展事件，随后处理 MCP 报告并 await 扩展资源发现。`extensions/runner.js:813` 按序逐个 await handler。RPC stdin 的 JSONL 读取器直到 `rpc-mode.js:642–644` 才注册。因此启动流程尚未完成可以解释进程活着而 get_state 没有响应；该解释尚未排除事件循环、App 管道或其他错误。

**FACT 事实**：`agent-session.js:2823` 的扩展 setModel 先查 provider 已配置状态，再 await `setModel`。`agent-session.js:2026–2042` 依次 await checkAuth、在 session 中记录模型变化、调整 thinking、await 扩展 model_select 事件。调用者如果没有进入回调、内部等待尚未结束、同步文件操作阻塞或事件未保存，均不能只凭现象区分。

**FACT 事实**：`models.js:288–295` 的 checkAuth 会调用 credential store；`auth-storage.js:337` 在修订未变时可复用缓存，需重载时通过异步锁，正常等待预算 30 秒。这里只分析实现路径，没有读取用户 auth.json，也没有证明该设备被锁阻塞。详情见 `checks/AUTH-READ-PATH.txt`。

**FACT 事实**：本包 pi-lens 的 session_start handler 在 `index.js:156960` await configureWarmAttach、156985 await ensureLSPConfigInitialized、157044 对 handleSessionStart 使用 5 秒 bounded、157056 await adoptHandoff；5 秒预算只覆盖被包裹的 handleSessionStart，不能证明之前或之后的 await 已有同样限制。`model_select` 在 157095 调用 applyToolSetPlan。

## 建议的最小诊断（待真实执行）

1. 保存当前 PID/starttime、APK/扩展/工作区身份、原事件、受控调试包日志和截图，确认未发生用户数据采集；用 App 正常停止该独立测试引擎，不删除任何锁。
2. 保留 APK、lens、工作区与配置，仅在引擎停止后依据扩展回执移除本轮 matrix fixture，重启获取新 PID/starttime，以同一 get_state 判据和等待时长观察。若仍超时，说明该 fixture **不是必要条件**；若恢复，则只能说明 fixture 存在或交互可能相关，不能单独归因。
3. 进一步使用隔离调试配置保留原 matrix、禁用 lens，再在新进程按相同门复测；通过产品支持的配置入口变更并复原。对照之间记录实际已加载扩展清单和包/资产身份。若两种单独配置正常而组合卡住，支持交互假设，但仍需直接过程证据。
4. 在独立诊断轮增加单个**另名**轻量心跳扩展：加载时在本人受控私有文件写一次标记，随后定时写时间与 PID；原 matrix 字节保持不变。先证明首次标记与加载顺序，再看 session_start 后心跳是否继续。继续只能证明该进程事件循环仍在运行，不证明 setModel 已进入；停止也可能是心跳扩展未启动、文件 I/O 自身堵塞或进程更换，需结合身份和日志。
5. 只读取本次调试包自己的 lens `sessionstart.log` 时间窗口，核对实际 HOME/PI_LENS_HOME；在日志中关联 `session_start fired` 与 `session stores from`、LSP/安装阶段和当前进程代。日志无记录不能证明 handler 未运行。若观察到 model-change 记录，说明已越过 checkAuth 和模型变更写入，但不能证明 model_select handler 完成；禁止读取或输出 auth 内容。锁目录只可在已确认归属的调试包下查看存在性/时间，不删除。

**UNKNOWN 未知**：真正的阻塞位置、事件循环状态、扩展执行顺序、认证锁持有状态和 get_state 管道现状，需上述控制实验与当轮过程证据。不得把静态调用链当设备根因，也不得修改原 fixture 或把诊断轮当 P9 验收。
