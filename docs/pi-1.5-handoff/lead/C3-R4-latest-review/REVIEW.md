# C3 最新交接复核与 large 分层排查

## 接收结论

**FACT**：已回源最新 C3-R4 的 REPORT/MATRIX、实际源码/主 APK/两版诊断 APK、服务请求、large 末图及隔离探针。本轮未操作手机、平板、ADB，未读取 trace-life/trace-v2 的未脱敏历史追踪，未改共享 App。只读重算的两份旧构建镜像位于 C3 原12个清理拒绝根内；未对这些根执行写入或清理，不笼统称作“未触碰”。来源：artifacts/ARTIFACT-CHECK.json 与原 final-artifact-audit/cleanup-plan 元数据。

**INFERENCE**：接收本轮限定证据，C3 保持开放。主包停止/重启、诊断生命周期、协议帧保真、large 完成及平板用例是不同条件；任一局部通过不能覆盖其余缺口。

## 包与证据边界

| FACT：对象 | 身份与实际范围 |
|---|---|
| 冻结源码 | `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`；600 ZIP 成员 |
| 主包 | `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`；主包、镜像及相应拉回包匹配，手机 large 失败绑定于此 |
| 已上机安全诊断 | `db5ff80aa0ca9181f7efd54bfdd85d661b21f887815583bc94ce55075777d36d`；可限定观察 SIGTERM sent=true、exit143、writer close 成功，不能转记为主包结果 |
| 结构化诊断候选 | `81b593417399b233c5cc253fa5bbffcdf1eb66c8d59d42ef5408dd51212f9bb5`；尚未上机，存在下述叶子字符串保真反例，不能继承前一诊断实机结果 |

**FACT**：前三个原始归档的双次 SHA 与 ZIP CRC、两份镜像及五份设备拉回 APK 均经独立读回；结构化候选另经 SHA/CRC 核对。来源：artifacts/REVIEW.md、artifacts/ARTIFACT-CHECK.json、structured/artifact-verification.json。

**FACT**：本轮 C3 包仍为 assetVersion13/pi1.5.0、W3 原资产 SHA `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，没有合入 leader 已交付的 schema 修复资产14。设备证据不得冒记为新资产14的验收。

**FACT**：db5ff 安全诊断的181条外层记录均可解析；129条 line raw 中123条有效、6条无效，6条均为 toolcall_delta。signal/exit/writer begin/ok 四条生命周期 raw 独立有效。来源：artifacts/RAW-JSON-CHECK.json、SAFE-TRACE-SUMMARY.json。

**INFERENCE**：该安全诊断可作限定生命周期观察，不能作为完整协议重放或完整 ID 归并输入。语法残留扫描0及12组假凭证测试不等于所有真实内容均已证明无泄漏。

## large 的已确认边界

**FACT**：原服务 serial6 为首 large 响应：A.blob512000字符、响应641425B；serial7 为 followup，含同一轮三个正确工具 ID 的结果，生成263B、stop与DONE终稿。请求日志在发送前写入，因此它证明生成及工具结果已到服务，不能独自证明设备读完终稿。来源：large/REPORT.md 与其请求白名单核对。

**FACT**：large-observation.json 为185.17秒仍未找到终稿；leader目视 large-result-29.png 中 B/C 运行中180.0秒，与对应XML仍运行的状态一致。单张截图没有完整显示 A 卡标题，不把它写成三卡同时全屏。该轮 interrupt 没执行，独立新轮的 interrupt 另行记录。

| FACT：独立层级 | 观测结果与证据 |
|---|---|
| 实际 Agent / provider / 原假服务与工具 | large6.65秒完成；large/agent-result.json |
| 实际固定 CLI RPC、真实 stdout | 基线 large7.55秒；abort 后新进程对照7.83秒；三工具结束并到 settled；large/rpc-result.json |
| 输出体积 | 原 Agent 对象序列268MB；实际 CLI RPC约6.72MB，最大帧约792KB；固定 toJsonEvent 去掉累积 snapshot，不能把268MB当线上流量 |
| 实际字体与参数布局 | 宿主512051字符布局169ms；三卡初始pump508ms、终态pump75ms；render/result.json，仅宿主参考 |
| 实际 App 传输和归并链 | Node由EngineService拥有，经过真实stdin/stdout、JSONL、SessionManager及ChatReducer；large7.955秒settled，557帧、三工具结束、三卡权威输出严格匹配且各图1，无串卡/partial残留，barrier/unknown=false，消费者异常0；pipeline/PIPELINE-RESULT.json、pipeline/COMMAND.json |

**FACT**：CLI 第一轮探针错误使用 --no-tools，导致工具未激活及 partial 超时；已保留失败，去掉该测试参数并断言实际工具声明后才取得上表结果。渲染探针最初的 API/句柄收尾错误也保留为测试自身失败，不记为产品红例。

**UNKNOWN**：上述有限 Windows 实验尚未复现 Android 的185秒未完成，不能据此确定网络、RPC背压、参数布局或框架消费的责任。仍需同一失败候选上的接收位置、消费位置及页面状态对齐证据；本轮没有根据猜测截断参数、延长超时或修改产品。

## 可直接修复的诊断问题

**FACT**：81b593 结构化候选的递归叶子仍调用 EngineLog.redactLine。该函数包含全局反转义与 JSON 解析/重新编码；独立反例中带合法转义引号和 Windows 路径的 JSON 参数从52变50字符，内层原有效而后无效；空白16变13字符。外层记录有效不等于 delta 保真。来源：structured/probe-result.json、probe.dart、COMMAND.json。

**INFERENCE**：问题定位到诊断叶子复用了面向日志展示的归一化入口；需复用遮盖规则，同时保留非匹配文本的原始转义和空白。该诊断问题不证明主包 large 停顿的原因。

**FACT**：已直接修订诊断候选两文件：EngineLog新增保留文本的脱敏入口，正常日志入口继续原来的归一化行为；诊断叶子及非JSON回退改用新入口。leader独立原反例实跑为修前27项中8失败、修后27项全通过，其中11项旧日志行为逐字相同。依据：structured/diagnostic-leaf-fix.patch、structured/leader-red-command.json、structured/leader-green-command.json及结果。

**FACT**：首个叶子修订仍在未闭合、60/100个反斜杠片段上触发2秒子进程超时；该版已封存在structured/history-before-boundary-fix，不作为最终入口。最终值匹配使用互斥分支，plain/escaped的30/60/100/1000反斜杠8项均及时退出0；完整转义凭证仍遮盖。依据：structured/boundary-results.json、structured/boundary-linear-proposal-results.json、structured/leader-boundary-results.json、structured/variant-delivery.json。

**FACT**：唯一当前补丁SHA256为 `7c1d0e4be49e12812bf9e4ce98f41ac4b21052215ed57af1c88cc6ddae1cc4ab`，基于已发布trace-structured源；leader在原基线上独立check/apply均0且两文件逐字节匹配。源文件也装入独立完整App副本检查；最终完整检查另记final-fix-checks，不能沿用此前240秒超时的未完成套件。依据：leader-patch-verification.json。

**FACT**：另以编译开关启用实际诊断入口，使用既有Fixture从LocalProcess.emit进入真实EngineService._onLine/_c3Trace并读取实际probe文件；没有复制私有helper。原基线测试退出1、最终源退出0；8个raw均可解析，delta/路径/空白逐字保留，三类假凭证遮盖。基线的App发布事件本来保持原值，失败仅在诊断记录；该红绿再次区分诊断问题与App主链。模型命令0。依据：entry/RESULTS.json、entry/README.md及命令日志。

**FACT**：leader 将最终两文件装入独立完整 App 组合后亲跑：dart analyze零问题、逻辑63/63、runtime70/70，四条检查命令含离线依赖准备均退出0，lib源文件前后哈希一致。此前240秒套件超时未作通过依据；最终测试使用完整预算，原失败保留。来源：final-fix-checks/RESULT.json、commands.json、logic.stdout、runtime.stdout。

**UNKNOWN**：本修订尚未构建诊断APK或上机；它不修改旧81b593 APK，也不继承db5ff的设备证据。当前测试限定完整单帧叶子，未证明跨帧拆开的任意凭证都可安全重放；现场继续使用独立本地假服务与假凭证，不导入真实用户配置。

## 仍开放的条件

**UNKNOWN**：主包 large 的实际卡点、完整同条件设备流式/缓存/像素与资源、忽略TERM及后代退出、前后台委派与恢复、生命周期、六包启动对照、平板关键用例和正式签名恢复均缺对应完整证据。C1四个设备相关行继续保持原 owner/部分状态。

下一轮设备排查须同时记录：同轮请求与工具ID、stdout字节/有效帧/解析错误计数、最后发布和最后归并事件、页面最后构建时刻。优先使用内存计数并在观察结束时一次导出，避免逐帧同步落盘改变时序；旧图、旧包及旧诊断结果不得替代新组合。

## 复盘

**FACT**：本轮保留了三个错误判据：探针--no-tools误关真实工具、将官方图片归一化注记误判为终稿多余内容、完整资产故障恢复套件的240秒预算过短。前两项已按实际契约更正；后一项保留超时记录并对最终源重新完整执行。源/帧/页面、原对象体积/实际RPC体积、正常日志/协议叶子各自核对，现有AGENTS关于回源和“现象不等于归因”的规则已覆盖，不新增永久规则。

**FACT**：交付核验后，本轮8个新根按已核实的系统临时绝对路径删除，逐项复读不存在；与原12根不相交，没有对旧根执行写入或清理。旧构建镜像精确路径的只读哈希回源已披露。来源：CLEANUP-TARGETS.json、CLEANUP.json、最终SHA清单。
