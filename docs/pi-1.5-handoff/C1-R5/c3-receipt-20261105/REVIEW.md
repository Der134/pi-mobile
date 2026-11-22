# C3四行新证据接收：主包large仍未完成

**FACT**：本次按原编号接收coding-agent-002／030／039、ai-014，原owner和FACT_PARTIAL均保留。全表134行仍为121本地／11部分／2未知，13行分组不变。只登记真实新增证据，不宣布C3或一期通过。来源：RECEIPT.json.fourRowsDelta及原R5完整表。

## 绑定与实际结果

**FACT**：回源v2源码SHA`9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`、主APK SHA`c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`及安全诊断APK SHA`db5ff80aa0ca9181f7efd54bfdd85d661b21f887815583bc94ce55075777d36d`；两个APK CRC通过，手机各轮和平板的安装后记录与对应SKU一致。主包资产/11消费者映射复用上次已核对的C4接收记录，未重建基线、未叠加R2、未覆盖C3源码。完整输入SHA在INPUTS.json。

| 原编号 | FACT：新增已命中的条件 | UNKNOWN：继续关闭所缺 |
|---|---|---|
| coding-agent-002 | v2主包成功／失败／取消三卡页面；实际large参数A带512000字符blob，服务首段响应641425B | 本轮large完整终态与未完成原因；同条件冷/热缓存负载、时间/资源及设备范围 |
| coding-agent-039 | 主包各自partial／终稿及图片语义；large后期截图仍可见运行卡，原语义树含三张运行卡 | Markdown／高亮缓存真实消费、像素对账及完整large终态；页面语义树没有协议ID，不能独立完成ID关联 |
| ai-014 | 主包有实际流式三卡、大输入页面及进程/内存采样文件 | 增量解析、归并器、可见渲染各层的同条件工作量、时间/资源；不据样本声称复杂度或提速 |
| coding-agent-030 | 主包停止前PID29844，停止后该UID快照只见App；重启PID334并有新请求结果，日志code143。安全诊断包另有signal/close时间戳 | 主包信号返回和writer close直接归因、忽略TERM、进程组/全部后代退出、真实旧代晚帧；不能拿诊断包补写成主包通过 |

**FACT（large未完成必须保留）**：从实际首段SSE拼接工具参数，A的blob长度为512000。服务serial6记录非followup响应641425字节，serial7记录followup=true响应263字节；`large-observation.json`为found=false、seenRunning=true、newRequests=2、elapsedSeconds=185.17。已目视最后`large-result-29.png`：B/C卡显示“运行中·180.0s”，上方A卡可见mode=large及长blob；同轮XML稍后采样含三卡“运行中·184.0s”。这些不同采样时刻与结束观察分别保留，不能称本轮large已通过。来源：RECEIPT.json.mainPhone.large、原server/requests.jsonl及large-result-29.xml/png。

**UNKNOWN（large归因）**：两个服务请求（包括followup）均已记录，但不能据此判定引擎最终事件是否完成、UI是否消费或哪层未终结。缺同一主包运行的请求／事件／工具终态／界面时间关联；需先回看现有原始材料，确需新增取证时由C3在独立结果目录续接，不覆盖历史输出。不把前代`final/`通过记录套到本v2，也不擅自调大超时或修改引擎。

**FACT（主包停止范围）**：主包UID10562的三个原始快照记录App PID29231，pi PID29844→未列出pi→新PID334；引擎日志记录已停止code143及再次启动。这支持本轮观察到停止和重启，不证明快照之间全部后代、信号返回或writer close。来源：before/after-engine-stop-processes.json、after-engine-restart-processes.json、engine-2026-11-05.log；原值和时间保存在RECEIPT.json。

**FACT（安全诊断单列）**：安全诊断generation1／PID23441依次记录SIGTERM sent=true、process-exit code143、writer-close-begin、writer-close-ok，时间为12:52:29.608861／.651882／.654783／.657712（原追踪时间串，无附加时区推断）；重启后的假服务新请求结果另有记录。同步日志会影响时序，该证据只归诊断SKU。来源：trace-life-safe/phone-diagnostic-safe/engine-rpc-trace.jsonl、abort-recovery.json；抽取的四行及行号在RECEIPT.json.diagnosticSafe。未读或导出未先脱敏的旧诊断原帧，也未将旧诊断包纳入接收。

**FACT（interrupt和平板）**：主包独立interrupt轮记录服务1次请求、截断流错误观察found=true；不把该错误当正常终稿。平板v2安装后记录同主包SHA、前台debug、3200×2136；engine-initial.xml无clickable节点，原脚本因找不到“引擎”安全退出。这里证明安装和入口受阻，不证明平板关键用例。来源：phone-interrupt/interrupt-observation.json、tablet-recovery-and-cases/installed-apk.json、launched-screen.json、engine-initial.xml和failure.txt。

**INFERENCE（处置）**：接收新增主包图文、正常停止/重启以及诊断包自身的生命周期证据；四行继续部分。优先把large未终结作为C3原任务的具体未决输入，随后按原四行取得缺失材料；不以诊断观测、手机或宿主替代主包全部条件和平板。依据是上述实际未完成与范围缺项；对应真实完整结果可支持后续改判。

**FACT**：C1本轮产品/资产改动、App检查、构建、设备、模型、GC及benchmark新增均为0，没有新临时根或清理操作；原审批拒绝目录未触碰。本接收是新增真实结果的状态登记，原整表计数不改。既有回源、分SKU和无证据不写PASS规则已足够，不新增永久规则。

**FACT（随后收到像素样本）**：C3的pixel-probe.json补充7个原图/截图样本、alpha及截图P3→sRGB数值；本次回核原图和主包成功截图SHA，记录于PIXEL-NOTE.json。**ASSUMPTION**：图像矩形定位、两次bilinear缩放及alpha背景合成是探针的建模前提，影响样本对应关系和预期色；被证伪时应撤回相应样本解释，不能据其判逐像素一致或产品缺陷。**UNKNOWN**：完整像素管线与冷/热缓存仍缺对应验证，002/039保持部分；本次未重算图像或新增设备采样。

**FACT（随后收到缓存源码）**：cache-source.json的5份源/发布文件哈希及72行摘录已直接回冻结源ZIP和绑定pi.tgz核对。pi-tui含渲染文本/宽度及weak token缓存；Flutter正文build调用parseMarkdown，工具代码行调用highlightLine，聊天列表另有脏标记缓存；EngineService走RPC。来源：CACHE-NOTE.json及原cache-source.json。**UNKNOWN**：这些静态事实不证明手机RPC页面实际消费pi-tui缓存，也不证明冷/热工作量已完成；002/039/ai-014状态不变，未将不同缓存层合并为一个通过结论。
