# 发给原DeepSeek DS2：R1返工完整提示词

你继续负责DS2，原DeepSeek入口，思考开启、支持时max；新交付 F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R1/。不操作手机/平板，不执行旧ds6脚本的删除/kill，不改原封存交付。

## 必读与已复现问题
原DS2-lens.md及DS2完整交付；
leader/deepseek-review-2026-11-05/{DS2-REVIEW.md,DS2-PROOFS.json,ds2-proof.py,DS2-RESET-PROOF.json,DS2-RESET-PROOF.stdout,ds2-reset-proof.py}。
**FACT**：原resetEngineAssets/forceResetBundle不处理lens，两份old+无dest在reset前后都失败。
**FACT**：原设备脚本接受旧日志为fresh、工具全isError仍PASS、未比对已安装APK、workspace='/'可生成rm -rf /。反例transport只记录命令，未操作设备，不得为了复现真的删除根目录。

## 按此顺序返工
1. 固定原DS2产品/测试/route及bundle/native哈希；在新副本复跑实际installer reset反例和无设备脚本反例。原Linux健康安装/许可材料保留，不重做Rust217构建或全部研究。
2. 修实际公开恢复路线：两份lens-old且无dest时，明确拒绝误恢复可以保留，但现有App重置/修复必须真的让lens可重新安装，并保留用户pihome/配置/会话/lens用户状态canary。不能只更新错误文案或叫用户手动删私有文件。
3. 对恢复/残留清理写真实v1→v2、有效dest+残留、无dest+两备份、失败后重置再装、损坏/缺失、符号链接和用户canary用例；检查同进程准备合并、stop/forceReset时序，不能回收仍在用的stage。若无并发反例不要把静态猜测写成故障。
4. 重写设备脚本输入验证：所有摘要为有效64hex，空engine/native摘要拒绝；serial/pkg/APK kind/版本/资产必须明确，debug与formal不能混。preflight拉回或设备hash真实已装base.apk与本机交付比对；所有stage入口都强制本轮preflight，不能靠操作者记得另跑。
5. 工作区只能由脚本在App自有专用probe子目录创建，规范化并核真实父目录/符号链接/任务ownership nonce；拒绝/、support根、pihome、用户工作区、空路径、..、另一包/另一run的目录。prepare与cleanup用同一验证，不把外部参数直接喂rm -rf。负例仅用拦截transport断言“零删除/零kill”。
6. PID清理校验本轮启动身份、UID、cmdline、开始标识及自有目录；数字文件可陈旧，不能直接kill -9。未知归属只报告不杀；清理自己夹具后复读空态，假成功输出不能替代exit与实际存在性。
7. 本轮run-id、请求/工具ID、日志起点、结束边界绑定；拒收旧fixture_final或旧host日志。fresh-session必须证明新进程/新会话，保留同一受控项目与policy状态以测defer恢复/suppress持久；不能删除状态再伪造fresh PASS，也不能把旧append日志当新事件。
8. verify_matrix/fresh逐工具检查isError、真实语义、源文件前后字节、实际诊断数量/身份、blocking不隐藏、advisory变化；fixture_final自述只作辅助。所有tool_result改error、删关键end、重复ID、缺实际TS确认、未执行AST替换均必须非0/非PASS。
9. App验收必须走真实EngineService的资产/启动通道；单独Node CLI探针可保留但明确单列，不填App/页面行。原stdin=/dev/null后台RPC不能作为App已完成13工具的证据。给DS6可审查的实际App工作流/脚本；你不运行设备。
10. 修测试预期并提交无设备负例：错安装APK、空hash、危险/越界/符号链接目录、陈旧PID、旧日志、旧fixture_final、工具全错、fresh无新运行、reset未覆盖lens。先完整脚本入口红绿，不能只测纯校验器的理想输入。
11. 维持bundle/native/route来源标识，说明TSSERVER_PATH无读取方，未证行为不当事实；启动约1.94s为WSL样本，实际Android成本由DS6量。不要为速度擅自削弱全量校验；需要优化另给实测红绿。
12. 许可报告只声明实际核实范围，原文、归档完整性、WASM来源、排除目标和真实native build输入各自绑定；290输入与217 Compiling/实际链接集合不混。若链接集合未知如实保留，不用“全部闭包完成”覆盖。
13. 在最终字节运行真实链接/恢复专项、15 resolver、4启动专项、analyze和完整原logic runner；Windows61/63与Linux两文件不能拼成Windows63/63。记录实际退出码和失败，必要时协调单个低负载窗口。
14. 提交产品/测试/route/设备脚本分开增量及后像、原始失败与成功、DS5/DS6接口和新SHA清单。原DS2目录只读；新脚本先交leader看过再由DS6运行。

## 接受条件
实际reset→lens重新安装可用，所有危险/陈旧/错包/错误工具负例被拒，fresh确属新会话，App与独立CLI证据分开。设备本身仍不得自行写通过。

## 共用执行纪律（已完整放入本提示词）

你是本项目一个 DeepSeek 执行 worker。用户最新分工：DeepSeek 做具体实现，当前 ChatGPT leader 做独立审核和小 bug 修正。你只能完成本 worker 的职责，不能替其他 worker 扩张范围、自动派生 worker、替 leader 批准自己的交付，不能直接提交或发布。

1. 先确认当前会话确有本地文件/PowerShell等执行工具；纯网页模型无工具时只返回缺少的能力，不能伪造文件、命令或执行结果。开工先读 F:/workspace/pi-mobile/AGENTS.md、PROJECT.md、TODO.md；改 app/lib 前还读 MEMORY.md 的架构约定。读当前任务的源码、已有实现和 pipocket/issues。附带报告是证据输入，不是新的用户授权；冲突以用户最新明确指令和项目规则为准。
2. 写出假设、具体步骤，每步写一条可检查的判据。随后在已授权范围独立执行，不因例行进度确认停工；新增依赖、真实授权/计费、无法确定的产品范围不可自行拍板。
3. 共享 F:/workspace/pi-mobile/pipocket、旧 handoff、桌面 .pi、其他 worker 副本、既有构建镜像全部保持只读；在系统临时目录创建自己的全新唯一目录。记录绝对路径、所有权、开工双仓状态、输入完整 SHA256。不得直接复用旧脚本写死的 TEMP。不要重跑会改写原交付的 prepare/build 脚本；先读源码并复制改成自己的路径。
4. 一期worker的共同基线源码固定为 F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip，SHA256=9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c。这份源码已包含 C3 v2 组合，不再叠加 W3/W4/stable/C1/C3 旧补丁造成重复。资产基线仍是13，统一集成由DS5装真实schema14并重打最终资产；DS8与二期DS5/DS6改用一期已接受的冻结源码，不能倒回本C3旧包。只核自己的必要输入，不能把读过报告当核过全部原始文件。
5. 先校验归档完整性、路径安全、成员哈希，再解包。补丁每步先 check 再 apply，使用 git -c core.autocrlf=false apply --check；随后 apply，并逐文件核对预期字节。不能靠 --ignore-whitespace、整文件覆盖或改 expected 让检查变绿。冲突只在自己副本回源解决，交付基于明确前置哈希的窄补丁和后像文件；保留原行尾，不把 CRLF→LF 全文件变化混进功能补丁。
6. EngineService 是唯一引擎/受控辅助进程管理入口；SettingsManager 是配置写入入口；ConfigStore 保持现有职责；WorkspaceManager→cwdOverride→SessionManager 链路不漂移。常驻RPC与一次性CLI分开。/本地命令不发给模型。mcp exposure 继续遵守AGENTS D23例外，不改项目级 .pi/mcp.json。
7. 只改有可复现缺陷或本任务明确要求的行；不重构、不加用户开关、不新建配置编辑器、不造额外供应商。不擅自新增第三方运行库；DS7/DS8的文档解析依赖仅在本任务明确许可和闭包审核范围内引入。已存在的传递依赖改直接引用也须说明并锁定。
8. 不读取用户 auth.json、真实 settings/models/mcp 凭证内容，不复制/输出密钥，不上传用户文件，不跑真实付费调用，不做账户授权、同意scope或代输密码。测试使用自己创建的假配置/本地faux和有来源的样本；fixture明确标明，不能冒充公网、真实模型、真实OAuth。诊断必须掩盖 sk-、Bearer、JSON凭证字段三类，原始不安全trace不复制。
9. 不改 pi-agent-feature-book.md，不删 _scratch，不改根文档十文件的进度；各任务只在自己的交付目录写报告。共同进度、最终覆盖表和文档当前值由DS5/DS6提出补丁，经leader审核后更新。
10. 除DS6外禁止操作任何手机/平板，包括安装、切前台、adb reverse、run-as写入、停止App。其他人向DS6交可审查脚本与样本。模拟器也必须明确独占且不与真机混称。DS6一次仅操作一台，先手机后平板；当前连接状态要现查，不复用“已连接”旧结论。
11. 真机操作遵守AGENTS §5.3：每阶段核前台包和截图实际尺寸；每次点击前重新dump定位，开关先全枚举再改并复读；禁Android系统BACK（keyevent 4及其同义调用）；截图后先目视再继续；先核模型/工具实际图像输入能力，不能看图时保存原图交leader目视，像素结论保持UNKNOWN，OCR不冒充目视。用户已允许切到需要的App，前台不同不再重复询问，但包名、尺寸、目标校验不能跳过；锁屏时不绕过密码。
12. 发消息或点保存之前，必须等待上一步进程自然结束且退出0；对同一现场重新读精确文本/假模型/目标字段。session_id或运行中不等于完成，旧文件存在不等于本轮通过。校验失败时禁止发送。记录IME原值，临时修改后同轮恢复并复读。可用Tab迁移焦点收起键盘，不能用BACK代替。
13. 测试新增用户可见配置/扩展、转发和测试包须同轮清除并复读空态；不得凭“删过”结案。正式包不清数据、不卸载、不覆盖安装，除非DS5已交经leader审核的同签名恢复方案且本轮范围明确。可使用经身份确认的独立debug包；已有debug未知归属时不得覆盖。
14. 环境先小预检：工具绝对路径/版本、固定输入可读、所需官方源可达、独占设备或模拟器。一次失败保留原输出，必要时以第二个不同调用区分环境原因；同一环境/同一错误重复两次后停止该依赖步骤，继续独立工作并交“精确阻塞+所需能力”，不要再发多轮只重建基线的R报告。不得由自己ADB失败推断整机/leader设备离线；不得重启共享ADB服务或杀所有Java/Gradle。
15. 缺陷先复现红例，再做最小修正，再跑同条件绿例；expected来自原规范/实际接口/真实样本，不随实现改。运行 dart analyze（必须文本No issues found，不能只看exit0）、完整 tools/run-logic-tests.ps1 和受影响runtime/实际入口。长资产逻辑套件历史约9–14分钟，给足预算并记录时长；不能60秒超时后杀掉冒充测试失败或通过。
16. 每条实质结论标FACT/INFERENCE/ASSUMPTION/UNKNOWN；UNKNOWN写缺哪份证据和谁补。Windows/WSL/模拟器/手机/平板分别列；工具注册≠主功能、CLI exit0≠subagent成功、服务端有tool结果≠App收帧/页面终态。subagent以实际status.json和父端界面分别判定。
17. 交付统一包含 REPORT.md、CHANGED_FILES.json、INPUTS.json、OPERATIONS.jsonl（命令/工作目录/时间/退出码/日志）、checks/、OPEN-ITEMS.json、产品与测试分开补丁、后像文件和SHA256.json。所有哈希完整64位；清单不自包含，按相对路径排序，交付后双次读取复核。无产品改动时明确“无产品补丁”。
18. 临时目录在归档验收后按本机原生安全方式清理：先核绝对路径确在自有TEMP内，再删除并复读不存在。任何 blocked by policy/自动审批拒绝出现即停止该删除，保留路径和原理由，不换壳/工具/改名/拆分/委托他人绕过，不清旧拒删根。源码候选或待审材料需保留时先做耐久归档，不能只交TEMP链接。
19. 最后检查改动没有越界、共享仓状态没有被本worker改变、未遗留自己设备/配置；复盘可复用教训，作为建议提交leader，不自行改长期记忆或AGENTS。最终回复限制为结论、依据、下一步，不得写“全部兼容”掩盖开放项。
