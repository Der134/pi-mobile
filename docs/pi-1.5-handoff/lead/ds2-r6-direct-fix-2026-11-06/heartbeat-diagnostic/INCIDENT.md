# 非隔离 help 调用事件

**FACT 事实**：2026-11-06 13:42:37.168 UTC 至 13:43:04.934 UTC（新加坡时间 21:42:37.168–21:43:04.934），为检查固定 pi 的启动参数，执行了 `Use-ProjectTemp.cmd D:\Programs\nodejs\node.exe D:\PiAndroidTemp\workspaces\heartbeat-c54f08753b8546ef\pi-apk\dist\bundle\cli.js --help`，cwd 为该独立任务根下 `work`。命令没有设置隔离 HOME、USERPROFILE 或 PI_CODING_AGENT_DIR，也没有禁用扩展发现；运行期间向该任务会话发送过 Ctrl-C。执行记录为 exit 1、时长 27.764 秒。

**FACT 事实**：输出包含 pi-lens 的扩展参数。这说明 help 调用并非按既定隔离条件运行；只从这些输出不能断言其没有读取用户认证、访问网络或修改配置。该调用本身没有发送模型提示词。终端输出中未见凭证值，未主动打开、读取、复制或输出任何 auth 文件。

**FACT 事实**：从本次 Codex 会话原始记录中精确筛选了该命令的调用及完成事件，保存为 [INCIDENT-ROLLOUT-RAW.jsonl](INCIDENT-ROLLOUT-RAW.jsonl)，SHA256 `df7a863edd8c7940687e7082d2de16e2fd6979c5d10bfbce1437fbf2873a2647`；[INCIDENT-RAW.json](INCIDENT-RAW.json) 保存同一命令和未截断聚合输出。原始接口只提供聚合输出，无法据此拆分 stdout 与 stderr；不重跑该非隔离命令。

**UNKNOWN 未知**：调用是否读取了认证文件、是否触发第三方扩展网络活动、是否改写了用户配置，或是否存在任何外部副作用，没有相应独立审计证据，不能确认；本轮不读取认证文件或改动用户配置。需要安全的进程级或文件级审计记录才能判定。

**FACT 事实**：后续 heartbeat 测试使用显式独立 HOME、USERPROFILE、APPDATA、LOCALAPPDATA、PI_CODING_AGENT_DIR，最小环境白名单、`--offline`、`--no-extensions`（仅显式测试扩展）、`--no-mcp` 和 `--no-context-files`，不使用用户工作区或认证文件；完整命令和输出见 [HOST-TEST.json](HOST-TEST.json)、[HOST-ERROR-TEST.json](HOST-ERROR-TEST.json)。
