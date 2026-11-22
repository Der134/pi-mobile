# Phase B 设备行清单（DS6 填写用）

> 前置：**Phase B 只在 DS5 最终冻结清单被 leader 接收后开始**；每行绑定同一身份。
> 手机与平板分列；手机条件缺失的行写 `UNKNOWN`，不得用平板代填。
> 模板字段见 `PHASE-B-EVIDENCE-TEMPLATE.json`；判据见根 `checks/DS3-R3B-CHECKLIST.json` 与 DS6 派发 §7–§11。

## 平板（serial 02888C1205441540；截图尺寸 [[3200,2136],[2136,3200]]）

| 行 | 场景 | 必须取得的最小证据 | 结果口径 |
|---|---|---|---|
| DS6-A1 | 采集可达 | 新 nonce：`uiautomator dump` 原始 XML + AndroidCLI layout JSON + 截图真实尺寸/sha256 + 操作者目视记录；App 节点 ≥8 且含 composer EditText / `发送` / ≥2 导航标签 | 只关闭「采集可达」，不关业务 |
| DS6-A2 | `/probe-state` 新 nonce | 原始响应（model/provider/session/leaf/nonce/stop 状态）、空自有会话、无旧草稿；localProbe 计数；modelSend=0 | 本地命令不外发、不读真实配置 |
| DS6-A3 | 工作区链 | 应用内选择器或 `/cd` 后的真实 cwd + 存在性 + nonce 回读；`/pwd` 与实际一致 | 目录漂移即 FAILED |
| DS1-1 | 首次保存 | 真实设置页首次保存的 Future 结束 + 页面可见等待/错误/重试；不做「等待即成功」 | 与 DS1 原判据同 |
| DS1-2 | helper 冷启/共同锁 | helper 冷启动 + 共同锁预算实测；被杀回收、reset、再装、会话配置 canary | 失败可见；不把 Windows 90/240s 当手机规格 |
| DS2-1 | 13 工具 | 真实 EngineService RPC 与包选择；每工具请求/响应/文件 hash/终态与页面对应 | 不用直接 shell 成功/预激活/fallback 冒充 |
| DS2-2 | LSP | 真实诊断确认 / TS2322 / defer / suppress；AST 与原生路径 | 与工具层请求对应 |
| DS2-3 | 索引/graph/激活/恢复 | 索引与 graph 终态；运行中激活；异常恢复；公开 reset canary | 服务端完成 ≠ App 收帧 |
| DS2-4 | 资源 | 默认堆 + 六包冷启/峰值/稳态；父/子进程分列，单位固定 | debug 与正式分列 |
| DS3-1 | 512000 large | 真实三卡各自图片/自己 FINAL/同 toolCallId 终态，无串卡 | 240s 门保留；185s 级未完成保留 STILL_RUNNING |
| DS3-2 | 停止 | 底部停止 + 显式停止两入口；旧引擎 pid+startTime+argv+parent 与显式旧 PID 查询 | ps 不可读 = BLOCKED |
| DS3-3 | 断流后新轮 | 断流后同会话新轮；case-c-tools 真实两请求合同（serial 相邻、follow-up toolIds=本轮三真实 id） | early 永不可 PASS |
| DS3-4 | 停止/重启/后台恢复 | 真实 PID 启动代与旧代晚帧；后台恢复后同会话身份 | 旧代晚帧无样本 = UNKNOWN |
| DS3-5 | subagent | 真实 `status.json` + 父页面截图 | 未运行 = 「不适用+原因」，整体 OPEN |
| DS4-1 | powerline | 独立 widget/queue/stash/偏好真实消费 | register 不当功能通过 |
| DS4-2 | ask + todo | ask 四类、todo 真实 CRUD | 页面与状态同包对应 |
| DS4-3 | websearch | 边界与受控联网 | 不真实付费/不越权联网 |
| DS4-4 | C4 配置 | 保存/清除/选择后**重开消费** | 配置消费者真实读取 |
| DS4-5 | schema | 最终 schema 接口按 DS5 真实 faux 夹具；包 4213/CLI11 不等于动态 MCP 全支持 | 逐原编号映射 |
| FORMAL | 正式覆盖/恢复 | 只有 leader 接受的同签名高版本恢复对与范围；前后会话/配置保全 | 本轮不执行 |

## 手机（当前 UNKNOWN）

| 行 | 状态 | 关闭条件 |
|---|---|---|
| 全部设备行 | UNKNOWN（无当轮手机条件） | 手机可用后按同表实测，serial/截图/会话/帧分列，不得用平板代 |

## 每行必填且缺一不得 PASS

1. 父端卡片：终止时原始尺寸截图 + sha256（**已目视**）、XML 语义树、三卡 label/partial/FINAL/图片可见性、同轮 toolCallId 对齐。
2. 进程：App/引擎 pid、startTime、argv、退出码；停止前后完整 ps 与旧 PID 查询。
3. 持久数据：session 路径 + sha256 + leaf/toolCallIds；配置删除复读。
4. 服务端：本轮两条请求行（工具 + follow-up）的 serial/mode/followup/deliberateDisconnect/responseEndsDone/responseBytes/responseSha256；**不存正文**。
5. 时间与资源：large 实际耗时、冷启/峰值/稳态（单位 + 采样点）。
6. 失败或 UNKNOWN：一行写清「缺什么 / 为什么 / 关闭条件 / 补证人」。
