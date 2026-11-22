# 当前可派发包：六个 DS 会话的当前指令

**FACT 事实**：完整审查见 [REVIEW.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/REVIEW.md)；三个输入清单已逐项双读核验。小修候选和验证范围随包附带，均未写入共享 App。

| 接收会话 | 当前工作 | 完整提示词 |
|---|---|---|
| DS1 | 修 Job 启动/握手/最终出口与收尾；R3尚不能当标准入口 | [DS1.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS1.md) |
| DS2 | 修源码与受管目录、tgz根/NOTICE、堆双通道，再真实构建与13工具 | [DS2.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS2.md) |
| DS3 | 延续此前R2脚本验收门修正，任务未加新轮次 | [DS3.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS3.md) |
| DS4 | 本轮接收通知，无需新增返工或重复实验 | [DS4.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS4.md) |
| DS5 | 可先接 DS4 已测SDK/运行字节做准备；等必要实现接收后最终冻结/恢复配对 | [DS5.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS5.md) |
| DS6 | 可先平板阶段A采集；阶段B等最终冻结及合格脚本 | [DS6.md](D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106/DS6.md) |

**INFERENCE 推断｜模型建议**：以上均 DeepSeek V4.1 Flash 1017，思考开启，最高可用档；实际不可见写 UNKNOWN。DS6 须能实际看图，否则图片门交 leader。

先并行 DS1/DS2，DS5同时准备；DS6无需等待即可做阶段A。DS4本轮不再返工；DS3继续此前已派修正任务，新结果仍需审核。每次命令经本包对应 Run-DS*.cmd，先运行 Verify-Environment.py。各提示词已完整包含共用规范，不需要再复制旧版历史正文。

**FACT 事实｜包的边界**：这是可执行入口、提示词、审查和小修候选包，F盘固定源码/SDK/历史证据仍是只读依赖（完整值见 FIXED-INPUTS.json），不是离线源码/APK全集。build/修正入口只补20个直接输入预检，不是传递闭包保证；DS2两Dart补丁只有check/apply/解析证据；DS1候选只修尾部状态门。

本目录耐久只读；带输出的检查/构建脚本复制到自己的 D 盘任务根再跑，不能覆盖本包 JSON。原SDK探针的历史临时路径已失效，随包只发断言窄补丁和已测证据，不提供可覆盖封存目录的旧探针执行入口。

**UNKNOWN 未知**：当前最终 App 完整门、合格设备同包矩阵、正式升级/恢复和外部授权尚需对应证据；本包不提升这些状态。文档预览/送模型功能仍属二期。

封存清单 SHA256.json 排除自身；发布核验记录 DELIVERY.json 位于 F 盘审查目录，绑定 ZIP 和清单完整哈希，避免自包含循环。旧派发包和原交付保留，当前只使用本目录入口。
