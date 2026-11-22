# DS6 执行手册 R1：C/D/E 生命周期（DS3-after-lead16-R1b）

**FACT｜基线**：脚本基线 = 已封存 37aeed0d… + 本交付两个补丁（先 baseline-narrow，后 lifecycle-additions），在精确 37ae 解包上 `git apply --check` → apply 两次后像逐字节一致（checks/patch-verification.json）。本手册不改变 DS6 的设备唯一操作者身份；本 worker 未执行任何设备命令。

## 0. 硬门（每次必须满足，失败即停，不降门）

1. 只用 leader/DS5 接受的同一冻结 debug APK；先核 APK SHA256 与安装身份（脚本每次 preflight/resume 都新拉 base.apk 复核），APK 变更即 BLOCKED。
2. 当前采集门必须先由 DS6 修好：真实页面 dump 含导航/composer/工具卡节点；仅外层节点时禁止继续（不得 VM 业务发送、不得目测坐标）。
3. 每次点击前重新 dump；禁止系统 BACK；只走应用内导航。
4. 截图后必须真正目视原图并用 PNG sha256 批准（`--resume --approve-visual <sha>`）；模型无视觉能力时暂停并交原图，不用 OCR/像素比例冒充。截图审批同时绑定 APK/run/轮次/PNG sha，未审/旧图/暂停后身份变化不得 PASS。
5. 每个全新 case 先建全新空会话 + 新 gateStateRoot/tag；同一 case 续跑才用 --resume。
6. 发送前必须经本地 /probe-state 新 nonce 证明当前 App 的 faux model/provider、当前单 session 与活动 leaf；localProbe 与 modelSend 分开计数。
7. 不得改载荷/缩小 512000/放大 timeout 凑通过；`largeTimeoutSeconds` 保持 240，既有 185.17 s 失败如实保留。
8. 逻辑轮身份：每个逻辑轮 = `<scenario>-<mode>-rNN`，持久在 run-state/rounds 与 sends.json；同一轮重发被 Device.send_blockers/StateStore 拒绝（不得清 sends、换 run nonce 绕过）；暂停续跑不换 ID、不重发。

## 1. 本地 faux 夹具（DS6 独占设备/端口/服务进程）

- 响应生成器（R1）：本交付 `fixtures/faux-server-r1.mjs`，源自 FINAL16/tablet/fixture-source/faux-server.mjs（0ea05fed…，响应生成字节不变），只追加派生元数据 deliberateDisconnect/responseEndsDone/responseTruncated；派生物已本地真实调用验证（checks/faux-metadata-check.json）。不得把派生服务器冒充真实供应商。
- 参考原 faux：C3-R4/final/device-fixture/faux-server.mjs = 3d37f4d9…（本补丁不改原文件）。
- probe 扩展：FINAL16/tablet/fixture-source/probe-engine16.ts = 4059744c…（与 C3-R3 的 1490f036… 不同，按本轮冻结输入使用）；必须把唯一 127.0.0.1:18765 改成 DS6 本轮自己的回环端口。
- 原图：FINAL16/tablet/fixture-source/image.png = 3778b71d…，46,259 B，4096×2048；逐字节回读。
- 触发词与语义：C1R2 success|error|abort|large|interrupt。large 的 A 工具参数含 512000 个 x；interrupt 响应被截断 65%、无 finish/DONE（deliberateDisconnect=true、responseEndsDone=false）。
- 传输纪律：新 nonce 远端根 + adb push + 复制进新包 + 逐字节回读；不要用 Windows ADB stdin 承载二进制。
- 服务端日志：requests.jsonl 只写派生元数据（serial/mode/followup/flags/bytes/sha256/toolIds/messageCount），不写请求/响应正文；case-c 缺派生字段即 BLOCKED。

## 2. 配置（device-config-r1.sample.json，全绝对路径）

新增 R1 键：`promptInterrupt`、`disconnectSettleSeconds`（默认 120）、`stablePolls`（默认 3）、`backgroundSettleSeconds`、`resumeUiSeconds`、`processPollSeconds`、`pauseReobserveSeconds`；`fixtureRequestLog` 指向本轮 DS6 自己的 requests.jsonl；`apkSha256` 由 DS6 拉回 base.apk 计算，禁止猜。

## 3. 执行顺序与命令（tools 目录下）

先跑 sealed 既有用例回归（宿主 37/37，不代表设备）：
- `python -B -m ds3r1.cli case-a --config <cfg> --tag <TAG-A>`
- `python -B -m ds3r1.cli case-b --config <cfg> --tag <TAG-B> --variant direct|bottom`

再跑 R1 新增案卷（同样 fresh 空会话门）：
- `python -B -m ds3r1.cli_lifecycle case-c --config <cfg> --tag <TAG-C>`
- `python -B -m ds3r1.cli_lifecycle case-d --config <cfg> --tag <TAG-D>`
- `python -B -m ds3r1.cli_lifecycle case-e --config <cfg> --tag <TAG-E>`

退出码：0 PASS、1 FAILED、2 USAGE、3 PAUSED_FOR_VISUAL_REVIEW、4 BLOCKED。暂停后：先实际看图，再以相同身份 `--resume --approve-visual <png sha256>` 继续。

## 4. 每案判据（R1 修订；不用于放宽）

- **case-c 断流**（C1-C6）：stop bar 消失且稳定（连续 3 次 dump 卡片集合/page/stop 一致，超时必须 FAILED）；所有新卡有权威终态（error），无 FINAL/无 assistant final；三张卡（协议期望）且 toolId 恰 3 个唯一、属本轮、与后续轮不相交；fixture 行 deliberateDisconnect=true、responseEndsDone=false、responseBytes>0、responseSha256 64-hex，且该行在发送基线之后、不比发送更旧；卡片 label/mode 与图片存在性为 protocol-UNKNOWN（见 `fixtures/CONTRACT-DISCONNECT.json`）：有图则必须三卡齐全，无图记录 UNKNOWN 不据此放宽其它硬门。C5 截图暂停=C-disconnect-terminal，审批后 C6 重观察（页面摆动即失败）。
- **case-c 同会话后续轮**（C7-C10）：success 轮独立轮身份、严格按本轮 toolResult 文本/图片/参数逐 toolCallId 绑定；旧断流卡逐哈希保留；ids 不相交；C9 截图暂停=C-success-round2-terminal。
- **case-d 后台/恢复**（D1-D12）：HOME 紧邻前前台包必须精确等于目标包（否则 BLOCKED 且零输入）；回前台后旧三卡 hash/内容保留、无重复、同一会话 path+sha256 未变、页面稳定；D7 截图暂停；D8 审批后重核；D9 第二轮独立轮身份，D10 再截图暂停，D11 审批后严格判据+旧卡保留+新旧 toolId 不相交。
- **case-e 引擎重启**（E1-E8）：每阶段 ps+/proc 硬断言——App pid/引擎子进程 pid+starttime+argv 路径；停止后原引擎进程必须消失；重启后必须新 pid 且新 starttime、App pid 不变；ps 不可读=BLOCKED，不能据页面文字通过；E6 终态截图暂停（绑定 APK/run/轮次/PNG sha 且晚于终态观察）；E7 审批后重核终态、截图绑定与进程身份未变。
- **large（case-a / case-b large 阶段）**：三卡各自 FINAL（A/B/C）+ 各图 + 同一会话 toolCallId + 每卡文本等于自身 toolResult 文本；late/串卡/截断一律不计通过。

## 5. 每个终态必须单列的产物（缺一即不得写 PASS）

1. 父端卡片：终止时 screenshot（原始尺寸 + sha256）+ XML 语义树；三卡各自 label/partial/FINAL/图片可见性；同一轮 toolCallId 与卡 label 对齐。
2. 真实 subagent status.json（仅当该轮确有 pi-subagents 运行）：路径模式 `<cache>/pi-subagents-uid-<uid>/async-subagent-runs/<runId>/status.json`，记录 state 原文、subagent-log、父端 subagent 卡；若本轮无 subagent 运行，写“不适用 + 原因”，不得代填；整体 subagent 验收保持 OPEN。
3. 进程：App/pi/引擎 PID、starttime、退出码；显式停止需记录停止前/后进程快照与 engine 日志 tail；不能只看 runner exit。
4. 持久数据：session 文件路径 + SHA256 + leaf/toolCallId；本轮新增配置与删除复读。
5. 服务端：对应 serial 的请求行 + mode + followup + deliberateDisconnect/responseEndsDone/responseBytes/responseSha256；不得保存请求/响应正文。
6. 时间：实际耗时（尤其 large）必须记录；若仍 185 s 级未完成，保留 STILL_RUNNING 与截图，不改成超时通过。

## 6. 与 DS6 交接口径（修订）

- 原始宿主 wire 计数边界：此前宿主 large 证据为 **555 条 JSON 记录 = 554 事件 + 1 RPC 响应**；该组合只说明本机链路收尾，不构成完整设备页面证据，也不证明设备终态。设备侧以同包 XML/PNG/session/进程为准。
- 组件的组合（reducer→产品卡片组合/宿主页面重建合同）不能替代完整设备页面；保留该界限，不把宿主 layout 当设备页面。
- **UNKNOWN**：旧代迟到帧拒绝未被 E 证明；C 断流卡 label/图片为协议未保证；设备 C/D/E 执行、large 185 s 归因、subagent status.json 与 512K 语义 label 设备开销仍缺证据。
- **FACT**：case-c/d/e 由本 worker 仅作补丁级/宿主级验证；任何设备结果以 DS6 原始输出与退出码为准，本 worker 不自行批准设备 PASS。

**FACT｜清理**：同一轮删除自己推入的 nonce 远端根（核 owner/canonical/全成员，禁通配前缀）、停 server、撤自己创建的 reverse（禁 remove-all）、删除自己的新 debug 包/夹具；IME 若改过必须还原并复读；复读用户可见配置空态。共享手机/平板正式包不得卸载/清数据。
