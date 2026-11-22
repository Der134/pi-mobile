# 给C2原会话的续做提示词

**INFERENCE（模型建议）**：优先ChatGPT编码模型（本环境标识gpt-6.1-terra），xhigh／扩展思考；如果界面没有该名称，选择可操作仓库和Android工具链的强编码型号。原生构建、执行限制和语言服务闭环由同一会话完成。DeepSeek v4.1 flash 1017可做独立的许可证/依赖清单复核，开启深度思考（若提供），不把该材料复核当产品验收。以上是任务分配建议，非模型能力实测。

以下整段复制给C2：

```text
继续C2，不重新做整轮Windows研究。leader接收这次阶段性材料，但C2未通过、未关闭。工作根F:/workspace/pi-mobile。

先读根AGENTS.md、PROJECT.md、MEMORY.md架构约定、TODO.md；读取docs/pi-1.5-handoff/lead/C2-review/REVIEW.md、C2/REPORT.md、C2/README.md和修订后的C2/SHA256.json，以及lead/W4-prompts-2026-11-05/C2.md。原C2报告及日志是历史证据，不要覆盖。新的实现交docs/pi-1.5-handoff/C2-R2/。

1. 校验输入与双仓状态。按原基线共享App→W3→W4 v2→lead stable-fixes重建独立系统临时副本；不要重复叠dialog-route，不叠C3负责的startup候选。先确认其他worker是否已有新的权威接口，冲突先比较，不覆盖。记录命令、cwd、退出码、原始输出和完整哈希。

2. 先运行修订的C2/device-check.py（C2_DEVICE_OUTPUT必须是不存在的新目录）。leader已在本执行环境以D:/Android/sdk/platform-tools/adb.exe查到两台真机并退出0，不能继续沿用“设备不可用”作为当前事实。若你的执行环境仍失败，记录实际可执行文件、版本、调用工具/环境、完整错误及允许的访问范围；比较是否运行在不同隔离环境。使用当前会话允许的工具访问SDK，不绕过权限控制；不得无依据地重置Winsock、防火墙或杀全部ADB服务，也不要启动nodaemon server与其他worker抢服务。无法解决时仅把设备实跑标为阻塞，同时继续第3–5步可独立完成的工作，不再次只交一份重复Windows报告。

3. 优先复用pi-lens4.4.8现有CLI接口。锁定ast-grep0.51.0官方源码commit、Cargo.lock、Rust/Android NDK版本，核实许可证及依赖闭包，完成可重现Android arm64构建或证明具体失败。必要工具链安装仅限隔离任务目录，不全局升级现有环境。Rust/NDK不可用时给出确切缺失组件、已执行结果和可执行构建脚本，继续其他不依赖项；不能只写“当前未找到Cargo”。不用Linux glibc二进制代替Android产物，不采用不明来源二进制。

4. Android安装/执行位置与C3现有EngineService和资产事务对接。先回源App现有libnode/nativeLibraryDir机制，实测候选可执行物的ABI、权限、依赖库、PATH及trusted/untrusted行为；不能直接假设files/cache下可exec。交独立资产清单与安装/适配补丁，未经集成者合并不改公共pi.tgz，不另起一套App进程管理。

5. 为导航/诊断固定一个具体语言和可运行语言服务（优先与现有TypeScript样本一致），记录服务版本、Node依赖、许可证、启动参数、大小及离线解析/启动结果。既然no_server是真实缺口，就解决服务发现/启动并用已知定义引用和已知错误验证；未确认文件不能计零问题。WASM parser仅作为候选实验，不能声称自动替代ast-grep匹配/重写/LSP；没有必要就不扩展第二条架构路线。

6. 在专用模拟器运行真实1.5.0引擎+固定lens包+本地faux。沿用修订schema，逐项运行13工具并保留结果：正确激活、outline/search、symbol/read、module/project/effective_config、replace预览/实际写入、navigation、diagnostics、真实诊断mark。使用工具名清单对账，禁止漏项再宣称全通过。冷索引等待有界且保留首轮未就绪结果；替换只能操作隔离样本，保存前后差异；mark必须由真实诊断产生，defer与suppress分列，suppress验证写入及恢复。模拟响应只驱动真实调用链，不替换工具实现。

7. 建表：工具→依赖及后端→Android输入→实际输出/错误→修复→证据→剩余限制。分别测试缺CLI、错误ABI/权限、缺语言服务及正常条件，避免把注册成功、空返回或外层退出0当工具成功。核心能力确实不支持时给出准确实现缺口和下一条可执行路线，不擅自降低原目标；也不必为了“有补丁”去修改本来能正常工作的功能。

8. 设备顺序仍C3→C2→C4，确认交接后再使用实体设备；不得并发抢同一设备/构建镜像。用户明确授权主动切到所需应用，无需因其他前台应用再次询问；切换后包名、截图尺寸、点按前重新读取界面和测试配置恢复仍必须执行。正式覆盖安装、签名/备份/恢复闸门归W6-A，本任务先做专用测试环境。没有物理设备结果时保持UNVERIFIED。

9. 交REPORT.md、产品/资产补丁（确需修改时）、构建及安装脚本、版本/许可证/依赖清单、13工具证据、尺寸/内存测量、输入/产物SHA256和复跑说明；区分产品补丁与test-fixture.patch。实际改App则按项目规定完成静态检查、相应逻辑及Android验证。最终收尾校验交付物，清理本轮测试物并复读，不删除其他worker目录。不读取、复制或输出真实auth.json，不发未经授权的计费请求，不提交git。

每条结论标FACT/INFERENCE/ASSUMPTION/UNKNOWN。你的交付重点是Android能力闭环，而非增加研究报告篇幅。
```
