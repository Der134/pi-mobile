# 复跑

1. 将本子目录的脚本复制到同级新目录，例如 large-rerun-日期；不要覆盖本交付证据。保持该新目录位于 lead/C3-R4-latest-review 下，使源码相对位置不变。
2. 在新目录执行 python setup.py，验证并解压固定 W3 资产到新的系统 Temp。
3. 执行 python summarize_original.py，生成只含结构、大小、时间和状态的原设备材料摘要。
4. 执行 D:/Programs/nodejs/node.exe agent_probe.mjs，直接测固定 Agent/provider。
5. 执行 D:/Programs/nodejs/node.exe rpc_probe.mjs，使用真实 CLI stdout 测基线及 abort→新进程序列。没有 --no-tools。需既有 Dart SDK，仅使用本机回环假 provider。

**FACT**：主入口 script 保留断言，结果文件仅在满足对应条件后生成。rpc-first-invalid-source.mjs 是失败历史，不是复跑入口。脚本不构建 App、不连接设备、不发送计费请求。

**UNKNOWN**：新系统 Temp 的清理需由执行该复跑的一方核验后收尾；本交付 work-root.json 只标识原轮次，不应在新实验中删除它指向的根。
