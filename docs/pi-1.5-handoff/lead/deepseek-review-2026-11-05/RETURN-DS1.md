# 发给原DeepSeek DS1：R1返工完整提示词

你继续负责DS1具体实现；使用用户原DeepSeek入口，思考开启，支持时max。当前共同锁补丁未被leader接受，不重做无关功能，不改原交付。新交付写 F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-R1/，在新的系统TEMP续做。

## 必读输入
原DS1完整交付及原DS1-settings.md；本轮leader审查：
F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/DS1-REVIEW.md
DS1-ROOT-REPRO.json、DS1-ROOT-REPRO.stdout、DS1-ROOT-REPRO-COMMAND.json
DS1-STARTUP-FALLBACK-TEST.dart、DS1-LOCK-FAILURE-HANG.json、DS1-REAL-PI-TIMEOUT.log。
审查临时目录之后可能已清理；以归档源码、测试模板和固定输入新建，不依赖日志中的旧路径。

**FACT**：root在实际EngineService入口独立复现：helper依赖故障、外部真实pi持锁时，App仍裸写shellPath/npmCommand；pi提交后二键丢失，App显示running。其余native/主引擎启动边界为明确受控替身，不冒称完整真实Android。
**FACT**：原Node程序抢锁失败后readline不关闭，7.068秒仍活着；原harness的timeout例约30秒才失败且holder早已释放，判据错误。

## 必须完成的步骤
1. 固定原源码/DS1后像/审查输入哈希；保留原DS1报告和失败，先在新副本复跑两个红例。验证不是只匹配异常字符串，而是读实际持锁状态、settings字节和时间。
2. 修engine_service.dart:1559–1599退路：helper依赖/启动/锁拒绝/协议/写入失败不能凭本地_current/_stopping为空推断无第二写者并裸写。已有共享settings可被外部pi/powerline访问时，失败必须保持原字节并报告；禁止删除他人锁或吞错误后继续running。
3. 保留既有安装前设置保存能力；用已有锁资源的最小可证准备/互斥路径实现，不能简单禁掉所有安装前保存凑通过。若需动engine_setup.dart仅限证实必要的首启/迁移写入协作，先记录精确入口和顺序；不扩到auth/MCP重写。
4. 修settingsLockProgram生命周期：锁获取失败、require/读/协议/提交失败、stdin提前关闭、父退出均有有界退出；锁失败时不得关闭/释放他人锁。锁获取预算及清理预算分别记录，不能靠父30秒看门狗才能发现5秒抢锁失败。
5. 给严格负例：真实pi持锁9秒且helper依赖故障，期间settings全字节不变；恢复helper/释放锁后新事务保留两方字段；真实锁占用超预算时在holder释放前失败且helper已结束，之后重试成功。把开始/失败/释放的单调时间和锁状态一起断言。
6. 保留已有坏JSON/UTF-8/root非object、用户shell/npm、no-op、null、同进程队列、真实powerline/真实pi双向、两App并发、陈旧锁和写失败矩阵；更正失败断言。不得改原expected或只换用假锁来躲红例。
7. 修harness耐久入口：去掉orchestrate.py硬编码已删除TEMP，显式参数/环境传node、pi CLI、pi SettingsManager、输入包/后像及输出根，预检非0直接停。新目录从耐久输入可复跑，原脚本不回写。
8. 修报告事实：清单成员/含自身数量、8项后像、原项目runner与自制parallel runner分列、冷启动样本各自来源/测量范围、陈旧锁阈值由下一竞争者回收而非自动10秒消失。保留Windows/Android区别，不编造新PASS。
9. 只交窄产品/测试补丁，基于原共同C3基线重建并叠加本次最终DS1修正，前后像完整哈希。powerline以DS4的006a9b6d后像为固定前置，不覆盖RPC队列等块；给DS5新最终入口摘要。
10. 分别跑analyze零问题、原tools/run-logic-tests.ps1完整自然结束并持久化exit/时长、受影响host/runtime及真实三写者红绿。不要四个worker同时跑重资产；原自制并行64文件结果只作历史记录。
11. OPEN-ITEMS明确Android/最终组合仍由DS6/DS5补，安装前/迁移未证明的互斥不再用“无第二写者”假设关闭。交INPUTS/OPERATIONS/补丁/后像/所有原日志/自洽SHA清单，最后双读。

## leader复审门
上面两个独立红例在不改原判据情况下变绿、没有新裸写退路、真实holder时序成立；重跑入口不依赖旧TEMP，原完整runner结果有实际exit。满足才交DS5，不能以“已交付”自行接受。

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
