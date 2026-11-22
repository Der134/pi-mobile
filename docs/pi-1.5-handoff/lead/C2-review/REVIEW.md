# C2 leader复核（2026-11-05）

**FACT**：收到的115项交付哈希全部匹配；独立对原W4两个探针文件执行test-fixture.patch的apply --check退出0。回源host-run/host-run2原始RPC，分别有14/16个工具结果。未独立重跑Windows RPC或Android lens。依据input-check.json、fixture-patch-check.json、tool-results.json。

**INFERENCE**：接受为阶段性研究/测试材料，C2不关闭；理由是没有Android产品实现、目标平台工具证据与语言服务，Windows成功不能替代。后续实际Android执行和适配能推翻未完成结论。

**FACT**：当前lead运行SDK adb devices -l退出0，手机3B1647011PA00000、平板02888C1205441540均为device。原C2环境的socketpair错误保留为历史事实。新记录：device-check-20261105-015929-227461/adb-commands.json和adb-1.stdout。

**UNKNOWN**：原ADB错误根因尚无同环境进程/权限/网络证据；不能认定设备损坏、USB故障或Windows网络损坏，也不宣称修好了原环境。当前成功只能证明本次执行环境可连接。

**FACT**：已直接修订device-check.py和README：独立输出目录、明确SDK路径和二进制哈希、超时及非零退出传播，仅version/devices；不再覆盖原日志或无条件运行nodaemon server。新脚本亲跑退出0。旧字节保存在before/；C2清单仍115项，已同步并逐项核验。

**FACT**：C2对旧Android激活参数错误、no_server、未覆盖诊断和假诊断defer均做了恰当限定。本轮没有发现应把这些结果改称产品成功的依据。test-fixture.patch用于隔离repro，不应用到App。

**INFERENCE**：ADB失败可以阻挡设备实跑，但不能阻挡锁定CLI源码/工具链、许可证、依赖闭包和构建候选；续做应分为环境恢复、离线实现、设备闭环三条，并保留可执行下一步。无需因缺少原生平台包预先重写整个lens或引入新WASM路线。

**UNKNOWN**：13工具的Android真实结果、完整语言服务依赖、构建产物和资源成本仍缺；见C2-CONTINUE.md关闭标准。共享App与真机本轮未修改。复盘：原日志覆盖风险已修；现有证据纪律足以覆盖，不新增永久规则。
