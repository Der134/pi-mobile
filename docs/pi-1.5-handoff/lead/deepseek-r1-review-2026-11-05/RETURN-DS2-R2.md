# DS2-R2｜修实际 App 设备脚本链路，补公开恢复组合证据

你是 DS2-R2，沿用用户指定 DeepSeek v4.1 flash 1017。开启思考，有强度档则选最高可选档；不要派生worker。只在新系统TEMP工作，不碰设备。目标是让真实主入口和夹具/校验器合同一致，不重复Rust编译、许可证搜集或全部重资产测试来稀释缺陷。

**FACT｜决定**：R1产品已经接入lens重置与崩溃态入口，可作DS5隔离组合输入；设备脚本仍拒收。本轮5个无设备拒收见证和静态入口错误见 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/DS2-SCRIPTS-REVIEW.md、DS2-R1-SCRIPT-PROOFS.json、ds2-r1-script-proofs.py。产品证据范围见DS2-PRODUCT-REVIEW.md。

## 输入和基线

- F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R1/ 整包，SHA256.json自身=5d6c444b42997c67a225e2c93f219a84e836a3536618ee0b8f6561ab7dfa966b；64项已由leader独立双读匹配，仍须开工复核。
- C3 source SHA256=9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c；check→apply DS2-R1 patches/product-r1-vs-c3r4.patch 和 tests-r1-vs-c3r4.patch，不叠DS2原稿。
- F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/small-fixes/DS2-R1-small.patch、VERIFICATION.json、LENS-STACK-TEST.dart、STACK-red/green.json、ANALYZE.json。该窄补丁在R1产品后像上保留原栈；check→apply后engine_setup.dart SHA256应=7bacd3be6943cb7f1a19b2c42a41d788b8809e9c9aa2400907a8f087d6442ccc。不要撤销该小修。
- 原21负例独立通过仅说明其覆盖范围；它们没有调用新的ds6_app_runner主入口。不得把21/21当本轮验收。

## 工作顺序与每步判据

1. 写输入、所有权、工具预检与步骤。读实际common/app_runner/events/workspace/pid/fixture/main、测试和APP-WORKFLOW，而不是只读报告。
   验证：必要输入哈希、check/apply、12后像逐项匹配；纠正R1报告为6项旧同、6项改/新增，非8/4；Windows61/63与Linux补验分开。
2. 复制leader证明到自己的路径，保持原断言，先跑本轮5红例：正常prepare→capture runId不衔接；错误父进程+普通文本+不存在截图仍PASS；无ownership生成删除；真实fixture字段无法通过mark；fresh stage未定义。
   验证：0设备动作，破坏性命令只记入fake transport不执行；假数据明确标记，proof不是产品通过证据。
3. 修完整主入口生命周期。一个测试系列持久绑定同一prepare身份、nonce、设备/包/APK/fixture；各采集阶段可有独立ID但归属于同一系列。prepare/capture的verdict=None不能被setdefault留成None。capture读取本轮实际下载XML文件，核dump/pull的exit、新文件和内容；stdout摘要不能当XML。指导App选实际workspace子目录，fresh A/B/C各有真实部署/切换入口和相互独立运行身份。
   验证：调用实际main连续prepare→capture→verify→cleanup的无设备完整正控能按约定退出；中断、旧bundle、混设备、错nonce、错APK均阻断。
4. 统一App公开workspace与现有所有权保护。若保留/sdcard路径，必须readlink/真实路径包含关系、设备/包/本轮nonce及实际owner标记全部复读后才写或删；不能只比较字符串。固定扩展名已有文件不得覆盖；新建目录、扩展内容哈希、创建者和清理后空态须核。extensionPath不可由任意bundle直接rm。
   验证：无owner、错owner、符号链接逃逸、prefix sibling、伪bundle/扩展路径与预存同名文件均零破坏性调用；清理仅自己新建内容，不碰用户文件。不能通过把测试对象换回私有CLI绕开App路径。
5. 修验收证据。删除父进程门的恒真分支，核实际App进程/引擎身份、starttime和本轮RPC事件来源；UI工具名子串不是卡片，screenshots非空不是截图。校验实际卡、文件存在、PNG尺寸/摘要与本轮关系；截图后人工目视暂停再继续。fake provider和当前App模型每次发送前精确绑定，不能为证明产品而运行独立CLI填App行。
   验证：错误父进程/旧卡/纯文本/不存在或旧PNG/尺寸错误均不PASS；App通道和CLI通道分别列证据。
6. 统一fixture与verifier的真实数据形状。初始化并校验fresh stage；mark从真实tool_result/disposition以同一调用ID关联，不能往测试正控注入真实fixture没有的字段。blocking真实存在及被服务确认、defer字节不变、suppress插注释且fresh确认后不再报原诊断均分别有判据。
   验证：用真实fixture执行产出的事件建正控（必要时只mock明确外部API）；不要仅手工拼PASS JSON；A/B/C有独立run与统一series；失败/缺数据必须FAILED或UNKNOWN，不能仍PASS。
7. 设备canary改为自己可控样本的实际字节摘要，不能把路径数或列表摘要称内容不变。不要读取真实用户auth/settings/models/mcp内容来补证；实际用户保全只能由DS6在其授权边界执行。
   验证：同路径改内容的负例会被识别，安全样本前后字节一致正例通过。
8. 产品只补公开EngineSetup.resetEngineAssets实际组合测试。覆盖坏lens残留→reset→实际ensure与quarantine最终内容、pihome假canary和并发边界；先如实记录两份quarantine被retainLatest裁剪的范围。本轮不擅自扩张保留策略，也不把未实测结果叫数据丢失；若发现违反既定产品恢复合同，给最小补丁和证据再交leader。
   验证：不是只调用LensAssets.reset；保留leader原栈测试红绿、analyze及受影响实际入口。产品若再改，跑完整原logic/runtime；纯脚本改动不为凑数重跑重资产套件。
9. 在自己的复制交付运行公开PowerShell/Python入口并验证退出传播、路径可携、输出不写封存树。系统签名/审批拒绝时停止该调用，不改策略绕过；可另记录AST解析及被允许的直接Python测试，不能冒称wrapper实跑通过。
   验证：原21负例保留，新5见证原判据转绿，真正App main全阶段正控和所有安全负例通过；0真实ADB/设备动作。
10. 交付 F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/，脚本/产品/测试分清补丁和后像；逐项记录仍待DS5/DS6的Android、13工具、截图和资源项。
   验证：清单双读、原交付和共享App不变、原行尾保留、只清自己本轮TEMP。别再只报负例总数。

## 拒收条件

App main未被测试；用CLI结果关闭App页；错误父进程或缺卡/PNG仍PASS；任何无owner清理；fixture/verifier靠测试专属字段凑绿；fresh仍只有文案步骤；将设备/许可证/全部13工具误记通过。你不批准自己的交付。

---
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
