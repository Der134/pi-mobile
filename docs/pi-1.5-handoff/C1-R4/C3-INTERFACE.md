# C1-R4 → C3 / C2 / C4

**FACT**：本轮主候选不变：W3→W4v2→stable→C1v1→guard→R2产品→R2 tests；manifest13/1.5.0。没有新增App或引擎产品补丁。顺序和完整hash见PATCHES.json、ASSETS.json、PRIOR-SEVEN-FILES-VERIFY.json。

**FACT**：chat_reducer.dart SHA256=24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391；R2产品patch=60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa；R2 tests patch=b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7。产品与测试七文件各自完整hash见原始清单，本轮重新逐字节核对。

**FACT**：直接读取当前C3-R3/final-ui/candidate-source.zip，七文件全匹配；该较新归档已包含R2修复。其额外UI代码及最终APK另绑定，不能重复叠C1或覆盖回旧候选。原C3旧candidate-source.zip缺R2的历史结论不适用于这一新归档。新归档sha、七文件实际sha及报告sha见evidence/C3-LATEST-BINDING.json。

**FACT**：C3 status、lead startup、C3实验startup仅做分别/顺序文本check/apply，均0；主284源码未并入。C2-R4/resume-20261105接口在同一绑定文件中记录hash，替换资产未混入C1。C2最新模拟器材料不能直接推定手机/平板组合通过。

**UNKNOWN**：C3负责最终组合、pending/代际/停止重启、取消画面、图片上限/放大及Flutter性能。C4负责生成schema与真实编辑器/页面字段、容器和ref跟随；本轮已列出172字段及44个直接描述缺口。C1不以引擎生成物关闭消费面。完整剩余判据逐项保留OPEN-ITEMS中的原owner。

**FACT**：本轮无设备操作；真实设备队列C3→C2→C4。外部OAuth未授权，未执行账户同意或受保护工具。不索取API key。后续产品/测试变动须给差异、完整hash和对应新证据。
