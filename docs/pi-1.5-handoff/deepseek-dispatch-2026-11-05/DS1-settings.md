# DS1 完整提示词：修复共同settings写入丢更新
**INFERENCE｜建议设置**：用户实际DeepSeek入口，思考开启，支持时max；否则记录可用档位。你负责具体实现，不负责批准最终合并。
**目标**：App、pi1.5.0自身与powerline在同一settings上交错写入不丢彼此字段，坏JSON不被覆盖；不把“进程内排队”说成跨进程修复。
**交付目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/。只写此目录和自己新TEMP。

## 事实输入与文件边界
**FACT**：lead/direct-fixes/C4-review/race-result.json保存真实“App读→powerline改→App提交”丢更新红例。config-settings-common-lock.patch为未完成草稿，未获完整绿例；其EngineService/SettingsManager整文件diff含行尾噪声，不能直接交付。
输入：C4-review/{race-inputs.json,race-command.json,race-result.json,CONFIG-TEMP.json,build_config_fix.py,files/}；C4-R1/main-task/{powerline-rpc.patch,REPORT.md}；W3/candidate/app/assets/engine/pi.tgz中实际SettingsStorage.withLock与proper-lockfile。
修改范围仅 app/lib/{config_store.dart,settings_manager.dart,engine_service.dart}、确有必要的纯Dart锁协作文件、对应测试，以及固定powerline index的共同writer函数。powerline其他RPC功能由DS4负责；引擎本体只有为共锁兼容确实必要的改动才允许并单列。

## 执行步骤和逐步判据
- [ ] 1. 在新副本复建固定源码；核原生pi SettingsStorage、ConfigStore、SettingsManager和powerline的真实读改写点。产出WRITERS.json，列文件路径、锁对象、锁路径、写入范围与启动前配置入口。验证：不存在把“只改App/powerline”误称覆盖引擎的结论。
- [ ] 2. 复跑现有红例，保留实际生成的before、extensionAfter、最终settings；断言powerline placement从above被覆回below，而App自己改动存在。验证：相同合法时序红例真实失败，不靠手写expected输出。
- [ ] 3. 读取proper-lockfile原实现，确定共同锁路径、realpath=false、重试/陈旧锁语义、全局与项目锁获取顺序。先交DESIGN.md中的精确协议和失败行为，再在该方案内直接实现，无需为例行代码再问许可。验证：三类writer确实参与同一互斥域，不另造互不识别的锁。
- [ ] 4. 审查草稿Node锁持有者：进程必须EngineService管理，ConfigStore不能引Flutter单例；stdout协议、stderr/退出、stdin关闭、helper崩溃/启动失败、正在持锁时stop/restart均有界。若采用它，实际验证冷启动开销及配置保存前置；不能让“尚未安装引擎资产”的既有配置入口永久不可用。若采用别的最小方案，说明与现有锁互通的实测依据，禁止新增第三方库。
- [ ] 5. 最小改App真实写入口，包括_ensureShellPath与_injectNpmCommand两处启动写入。坏JSON/非法根必须拒绝、保留原字节；不能catch后{}覆写。验证：SettingsManager入口仍保留，原有合法配置与用户自定义shell/npm保持。
- [ ] 6. 在DS4固定RPC powerline后像上只改共同writer；按原全局/既有项目选择语义获取锁后重新读、改、写。缺协作环境时移动端不能静默裸写；桌面原行为不扩大变更。记录输入/输出index完整哈希交DS4/DS5。
- [ ] 7. 用可控并发握手重放App↔真实powerline、App↔真实pi SettingsStorage、两个App写入；分别反转先后顺序。不要在持App锁的同步回调里等待另一个writer并把人为死锁当产品失败。验证：所有独立字段合并保留、串行次序符合日志；不是只判断进程exit0。
- [ ] 8. 增加锁超时、helper退出/截断协议、写入失败、坏UTF-8/坏JSON、设置根非object、项目不存在/已存在有powerline、自定义值、安装前配置保存与引擎启动中保存用例。验证：失败不留部分写入，不永久占锁，后续正常保存可恢复；不得吞异常制造成功。
- [ ] 9. 生成保留原行尾的窄产品补丁和独立测试补丁，回原字节check/apply并核后像。运行analyze零问题、完整逻辑及相关runtime；记录实际计数和资源开销，未完成明确列出。
- [ ] 10. 写INTERFACE-DS4-DS5.json：App涉及块、powerline前后哈希、是否改引擎资产、与DS2 EngineService交叠、准确合入顺序。交可应用版本及真实红绿，不把未跑的锁方案包装为完成。无设备结论。

## 关闭条件
三writer共锁的真实交错和失败恢复均有同一最终字节证据；现有配置/启动用例不退化，补丁无整文件换行噪声。缺一项则DS1开放，不交“可直接发布”。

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

