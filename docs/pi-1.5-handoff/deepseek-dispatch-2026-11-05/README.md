# PiPocket 1.5 收尾与二期文档功能派发计划

> For agentic workers：按本文件的独立worker任务逐项执行；如环境具有 superpowers:executing-plans，可用它跟踪任务，但不得因此自行增加agent、要求用户重复选执行方式或改变本次分工。步骤使用可勾选清单。
>
> **Goal**：一期完成固定pi1.5.0、本地schema九反例修复、六包与Android组合；一期审核后，二期交付文档/图片本地阅读和明确选择后发送模型。
>
> **Architecture**：保留EngineService、SettingsManager、工作区和两执行通道的现有边界。实现worker各用隔离副本；DS5独占集成，DS6独占设备；ChatGPT leader独立审核与小bug修正。
>
> **Tech Stack**：当前Flutter/Dart、Android Kotlin、内嵌ARM64 Node、pi1.5.0与六个固定扩展。新文档库必须先完成DS7探针和许可/依赖闭包。
>
> **Spec**：用户最新“所有worker停止、DeepSeek接具体工作、leader只审核和小bug”；O1预览与模型输入、O2手机和平板、O3两期；既有派发v3、W0-F/W1/W2、C1–C4和本目录固定输入清单。

## 一、当前可继承的事实与不能继承的结论

**FACT**：本文件是新的执行分工，取代旧计划里的模型分工。旧报告保留原字节与历史结论；“已交付”不等于问题关闭。来源：用户最新指令；本目录INPUTS.json。

**FACT**：当前内部实现worker均已停止。手机已清除本轮两个probe文件、恢复输入法、移除18876转发和独立debug包；清理复读见 lead/direct-fixes/phone/CLEANUP.json 和 SERVER-CLEANUP.json。平板本轮未操作；用户称其他worker已停，DS6仍须现场核对旧测试包/残留和设备归属，不能把旧C4记录当永久占用或当已清理。

**FACT**：统一副本仅核过C3冻结源码600文件，并成对放入真实schema资产14、核验6421成员；没有合入lens/C4/共同锁，也没有运行统一检查或构建。见 lead/direct-fixes/unified/HANDOFF.md。系统TEMP副本只是只读参考，正式重建从耐久归档开始。

**FACT**：schema原9反例已实际修复，本地源码/打包运行包4213/4213、完整测试8732通过/17跳过；真实资产13→14安装已测。它是pi1.5.0本地补丁，非官方新版本；新候选134行是122本地/10部分/2未知，旧C1-R5的121/11/2仍为历史。见 lead/schema-nine-fix/REPORT.md。

**FACT**：C2实际13工具的最终Windows夹具20项检查、新进程defer/suppress边界7项检查通过；这不是Android证据。新的安装接线候选有15个实际resolver场景和4个启动专项日志，但未完成产品补丁交付、完整组合检查及Android原生链接验证。已把12个变化文件冻结在 C2-INCOMPLETE-OVERLAY.zip；不能原样称已验收。其pi.tgz仍未打入新的路由。

**FACT**：共同settings丢更新已有真实引擎+powerline红例；config-settings-common-lock.patch只是未验证草稿，含两个整文件行尾大diff，没有完整绿例，不能直接合并。见 lead/direct-fixes/C4-review/。

**FACT**：手机同一主调试包的新会话large曾正常完成；取消后的A/B/C卡保留部分文字和图片，正常停/启后的success/error也取得终稿。后一轮顺序large虽有后续请求，但发送时前置进程未结束，精确文本门失败且UI采集失败，不能列为完整通过。此前185秒停滞仍需调查。见 PHONE-REVIEW.md。原主APK仍为资产13，不能给最终资产15背书。

## 二、固定输入和版本

**FACT**：唯一共同源码起点是 C3-R4/final-v2/candidate-source.zip：
9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c。

**FACT**：schema14真实pi.tgz：
b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801。
manifest：
c5a2f0dc343cdbc5b7dd5b1e089ddcd25b071c83f3c9d6001d3a294fd79d4200。

**FACT**：C2原候选lens-assets-candidate.tgz：
6563b91213bb4135591b174bc9df322b8f6bd6487da1c7adbbf57247bf97f0ed。
新未验收bundle v2：
de3ce94678b18f97894de14c14681f32f2df848175ce8134c47344e46349a563。
Android native CLI：
ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def。
新bundle 1678文件，native单独打包，不能说tgz自带ELF。来源：C2-INCOMPLETE-OVERLAY.json、C2-integrate/asset-build.json。

**FACT**：固定六包是 pi-web-access0.46.0、rpiv-ask2.15.0、rpiv-todo2.15.0、pi-lens4.4.8、pi-powerline-footer0.22.0、pi-subagents0.84.0；本机magpie.ts为第7实例，不自动纳入六包或读取其私有配置。来源：W1固定报告。

**INFERENCE**：计划把最终重打引擎资产预留为15、恢复资产至少16；若现场发现15/16已被新构建占用，DS5须在VERSION-RESERVATION.json说明冲突并选严格更大值，不复用相同标号代表不同字节。正式versionCode同理现场计算，不能在此硬猜。

## 三、模型与思考设置

**ASSUMPTION**：执行入口沿用用户此前给出的DeepSeek V4.1 Flash 1017显示名；未验证它与官方deepseek-flash别名相同。每人记录平台、实际响应model、协议、思考设置；不换成未获用户指定的ChatGPT模型，不把显示名写成上游认证版本。

**INFERENCE**：DS1/DS2/DS3/DS5/DS8用思考开启、max（该入口支持时）；DS4/DS6/DS7用思考开启、high。若平台仅有“思考开/关”，用开并记录“无可选档位”，不能虚构已设max。此分配依任务的并发/生命周期/跨层复杂度，不是已测的模型胜率。

**FACT**：官方当前文档列出thinking enabled及low/high/max；OpenAI兼容接口示例使用reasoning_effort与extra_body.thinking。实际第三方入口是否透传必须另查；不要为了本派发去读用户key或跑计费请求。来源：[DeepSeek官方思考模式](https://api-docs.deepseek.com/guides/thinking_mode/)（2026-11-05读取）。

## 四、分工、依赖与调度

**INFERENCE**：推荐如下分工；表中“可立即”只代表允许从固定输入开工，不代表已执行。用户手工派发，不自动启动外部会话。

| worker | 具体产物 | 思考 | 起点与依赖 | 允许设备 |
|---|---|---|---|---|
| [DS1](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS1-settings.md) | settings共同锁最小产品补丁、真实跨进程红绿 | max | 可立即；与DS4对齐powerline后像 | 无 |
| [DS2](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS2-lens.md) | lens真实安装/升级/恢复/路由/许可证补丁 | max | 可立即，接已有未完成overlay；设备探针交DS6 | 仅独占模拟器 |
| [DS3](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS3-stream-lifecycle.md) | large/取消/生命周期问题定位及必要产品补丁 | max | 可立即；先补自动化门，实机脚本交DS6 | 无 |
| [DS4](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS4-extensions-consumers.md) | powerline/web-access/六包剩余适配与C4消费证据 | high | 可立即；powerline共享writer只由DS1改 | 无 |
| [DS5](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS5-integration-build.md) | 唯一集成、真实asset15、debug+正式/恢复包 | max | 先建输入账；合入须DS1–4交付且leader审核 | 无 |
| [DS6](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS6-device-evidence.md) | 唯一设备操作、13工具/六包/生命周期/覆盖表 | high | 先只读预检；按DS3→DS2→DS4→最终组合排队 | 手机后平板、独占 |
| [DS7](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS7-document-probes.md) | 文档解析依赖/许可/真实样本探针与选型 | high | 阶段A可立即独立探针；不改App | 无 |
| [DS8](F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/DS8-document-product.md) | 文档阅读与明确发送的产品实现 | max | 一期leader验收+DS7选型通过后才执行 | 无，交DS6续测 |

**INFERENCE**：相同文件只在隔离副本并行，不代表最终可以盲合并。EngineService同时涉及DS1/DS2/DS3，DS5按功能块回源合并并在最终字节重跑；powerline index由DS4以C4功能补丁为基线，DS1只提供共同writer增量，DS5核对两者后像。DS2改引擎package-manager；DS5将该改动与schema14真正重装入pi.tgz，绝不只改manifest。

派发顺序：

- [ ] 第一批发DS1、DS2、DS3、DS4；可同时发DS7独立研究探针。验证：每个worker交开工INPUTS/归属，未写共享源。
- [ ] DS5先只建立输入清单与可复建基线；DS6先只读工具/设备/残留，记录自己的LEASE.json。验证：无未知来源安装、无设备抢占。
- [ ] DS3先交复现/诊断脚本，经leader读脚本后由DS6执行。DS6随后按DS2、DS4脚本使用明确绑定的候选包。验证：每个任务有精确SOURCE/APK/资产/工具哈希。
- [ ] DS1–4交付后leader逐个审核；DS5只合入已接受的版本。验证：每步check/apply、后像一致，冲突有说明。
- [ ] DS5构建冻结候选；DS6在同一最终候选验证手机和平板。失败退回对应实现worker，DS5重建新候选，受影响检查重跑。验证：不把前一APK证据挪到新APK。
- [ ] 一期leader明确验收后，发DS8。DS7/DS8发现依赖/许可/原生闭包不满足，先回DS7修探针，不由DS8强制override依赖。
- [ ] 二期DS8交补丁，DS5从一期已接受源码另建二期集成；DS6复测阅读/发送并回归一期关键路径。验证：本地预览零自动上传，模型接收内容/页码/图片真实可核。

## 五、总约束和审核关注点

**FACT**：用户已允许切换前台和测试，但没有提供真实账户授权或本轮计费预算。外部OAuth、ARM32、macOS等缺环境的行必须保留；不通过改“不适用”清空。

**INFERENCE**：以下五类是优先审核面，对应提示词已安排用例：
1. 配置并发：App、引擎、powerline共用同一把锁，异步停止/失败不得落回裸写（DS1/DS5）。
2. 资源安装：坏归档、原生ABI/哈希、真实符号链接与升级失败，用户状态不被bundle覆盖（DS2/DS6）。
3. 流式终态：有tool结果但App还运行、旧进程回调、取消后图文、仅滚离底部未看到终稿（DS3/DS6）。
4. 证据错配：主包/诊断包、临时副本/最终源码、Windows/设备、服务器写入/实际收到严格分开（全部/DS5/DS6）。
5. 文档输入：原生64KB闸口、伪MIME、ZIP展开/图片像素/扫描页、预览自动发送及非视觉模型（DS7/DS8/DS6）。

## 六、交付与leader职责

执行worker交自己的完整报告/证据/补丁；leader审核原始事实、拒收范围外修改，能局部修正的小bug直接修正并在同一候选重新验证。需要重做架构/跨层实现/新增大功能时，leader写精确返工项交原DeepSeek worker，不接手大实现。

**INFERENCE**：小bug指可独立复现、影响局部、无需改变公共接口/资产安装协议/状态机的修正；不能仅按行数判小。共同锁、large归因、lens生命周期和文档管线都不是“小bug”。

交付完整文件：
README.md本计划；COMMON.md共用纪律；DS1–DS8的独立完整提示词；INPUTS.json固定输入；C2-INCOMPLETE-OVERLAY.zip/JSON未完候选耐久快照；PHONE-REVIEW.md本轮手机证据边界；DISPATCH-CHECKS.json派发自检；SHA256.json交付清单。复制某个DS提示词整份到对应会话即可，不需要再拼COMMON.md。

验证入口：python -X utf8 F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/verify-dispatch.py。默认只读复核49个主输入和本目录交付双读哈希；有漂移先对账，worker不得用--freeze重建预期绕过失败。完整提示词与未完overlay的打包副本为同级deepseek-dispatch-2026-11-05.zip；ZIP完整性及摘要另记deepseek-dispatch-2026-11-05.zip.sha256.json。

**UNKNOWN**：一期正式包/恢复包、最终手机平板组合、真实外部授权、二期样本/依赖选型仍未完成；关闭材料由各worker按本提示词提交，leader不会以计划文件代替完成证据。

