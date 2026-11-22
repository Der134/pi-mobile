# 真实 Node → EngineService → SessionManager → ChatReducer

**FACT**：最终独立测试退出0。固定 C3 v2 源码上的真实 EngineService 启动本地 Node/pi1.5.0，使用实际 stdin/stdout JSONL，经 SessionManager.consumeRunEvent 送给实际 ChatReducer；没有人工 emit end/settled 或归档原帧。来源：COMMAND.json、pipeline.stdout、PIPELINE-RESULT.json。

**FACT**：large 在7.955秒到达 settled：557帧、6,734,530字节、最大单行797,615字节；3个真实工具终态、3张工具卡，A卡参数512,051字符。三卡 output 与同ID实际 tool_execution_end 的全部 text 块拼接值严格相等，各含自己的 FINAL、没有其他卡 FINAL 或 partial，图像项各1，running/error/aborted均false。最终助手文本到达，runBarrier/runUnknown均false，无消费者异常。来源：PIPELINE-RESULT.json。

**FACT**：服务实际收到2次请求，第一轮含 c1_multi 声明，第二轮为 tool followup；测试同时检查真实执行终态，不把“有最终助手文字”当成工具运行通过。来源：SERVER-METADATA.json、safe_fixture_server.mjs、pipeline_test.template.dart。

## 首两轮失败判据的更正

**FACT**：run1-strict-output-equality 和 run2-terminal-block-metrics 均保留退出1的原结果。错误判据把最终卡 output 严等于扩展原始7字符 FINAL-A/B/C；实际 Node 工具包装层对图片归一化，另加107字符的官方 Image 注记，因此 wire 的 tool_execution_end 和 toolResult message_end 都是7+107=114字符，App output也为114，并无 partial 残留。来源：两轮原日志、PIPELINE-RESULT.json 的 terminalTextStats。

**FACT**：固定 W3 代码中 agent-session.js 的工具结果处理调用 normalizeToolResultImages；tool-result-images.js:41–42把 processed.hints作为 text 块加入结果；image-resize.js:94产生 `[Image: original …]` 注记。四份来源的哈希与片段在 RUNTIME-SOURCE-BINDING.json、runtime-source/。冻结 ChatReducer 的 contentText 会拼接全部 text，成功终态按同ID填卡。没有修改这些产品代码。

**FACT**：最终测试的正确判据是 App output 严等于同ID真实 wire tool_execution_end 的所有 text 拼接值，并额外核自己的 FINAL、排除另外两卡的标记和 partial、核107字符块的官方 Image 前缀；不是把严格相等简单改为 contains。来源：pipeline_test.template.dart 与最终 PIPELINE-RESULT.json。

## 范围

**FACT**：测试只替换 Android 原生平台边界和启动器的可执行路径；实际引擎进程仍由 EngineService 调用 launcher 管理，真实管道、JSONL解析、RPC关联、SessionManager消费及ChatReducer归并均执行。输入源、相关代码/原测试/锁前后哈希相同。来源：inputs.json、source-stability.json。

**FACT**：本地服务复用原 createFixtureServer 响应生成器，只将原同步请求日志 append 改为内存白名单，未保存 body/response。该修改会改变服务日志I/O时序；测试不声称复现所有原设备条件。引擎使用隔离 home/workspace、固定本地假provider、--no-session，没有访问真实 auth 或发起计费模型调用。来源：safe_fixture_server.mjs、SERVER-METADATA.json、test-config.json。

**INFERENCE**：本机固定大输入可以经三层实际代码完整收尾，未重现手机185.17秒未完成；该结果支持排除“同输入在所有平台必然被这段链路丢终态”的推断。它不能排除手机布局、资源、原生管道和时序条件，不能关闭 Android 主包 large 或设备验收行。

**UNKNOWN**：本测试不运行 ChatPage 布局、不验证图片像素或可见交互，不绑定新schema资产14；这些需要相应冻结候选和设备/渲染证据。这里固定的是资产13/原W3引擎与C3 v2 App源。

复跑：先在新的临时根解包 `C3-R4/final-v2/candidate-source.zip`（SHA9cba3213…5da2c）并完成固定锁 offline pub；另解包原W3资产（SHA65fb4a06…baf8b8c）。设置 C3_PIPELINE_APP 为该app目录，C3_PIPELINE_CLI 为解包pi-apk/dist/cli.js，再运行 `python run_pipeline.py`。应先确认没有其他 Flutter 测试占用同一 app build cache。

**FACT**：本轮三个临时根分别记在本目录及两份历史轮次的 temporary-root.json；未尝试删除，交由 leader 收尾。先前被拒绝的12个根没有被改动或清理。
