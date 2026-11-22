
# 六会话当前最终派发入口（含 DS3-R2 复审）

**FACT 事实**：三份既有清单及新 DS3-R2 的397项均已逐项双读核验。审查、小修及验证范围见 [REVIEW.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/REVIEW.md)；前轮完整结论保留为 PREVIOUS-REVIEW.md。本目录替代前一派发入口；旧封存不改、不删。

| 会话 | 当前动作 | 完整提示词 |
|---|---|---|
| DS1 | R4：修 Job 启动/握手/终态硬门 | [DS1.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS1.md) |
| DS2 | R4：修源码、受管目录/安装、NOTICE、双通道及真实构建/13工具 | [DS2.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS2.md) |
| DS3 | R3：真实两请求关联/等待、恢复与响应验收门 | [DS3.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS3.md) |
| DS4 | 已测 SDK/运行字节条件接收，本轮无需返工 | [DS4.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS4.md) |
| DS5 | 并行准备已接收部分，必要实现通过后冻结/恢复配对 | [DS5.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS5.md) |
| DS6 | 平板阶段A可先做；阶段B等最终包和合格脚本 | [DS6.md](D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2/DS6.md) |

**INFERENCE 推断｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，最高可用档；入口不显示则UNKNOWN。DS6须能实际目视原图，否则停相应门交leader。

每个会话只收自己的完整提示词。DS1/DS2/DS5/DS6正文保留现有任务，不因换派发目录再开重复会话或重做已完成实验；每次命令改用本目录Run-DS*.cmd，先跑Verify-Environment.py。DS3按R3新增判据修正；DS4仅收通知。

本包是提示词、入口、审查与小修候选，依赖只读F盘固定源码/SDK/历史证据，不是离线源码或APK全集。目录耐久只读；所有带输出的探针/构建复制自己D任务根再跑。各新shell/子进程按AGENTS §5.8验证D盘环境，不改全局环境或共享App。

**FACT 事实｜小修边界**：DS1只修尾部门；DS2两Dart候选只有check/apply/解析证据、尚须完整目录生命周期与资源实现；DS4直接输入预检及断言候选已做局部检查；DS3旧root删除入口已另存修正并按独立证据限定范围。全部没有合入共享App或代表设备通过。

**UNKNOWN 未知**：最终App全门、平板同包功能、手机、正式覆盖/恢复及外部授权仍待对应证据。文档功能仍为二期。完整SHA256在清单和F盘DELIVERY.json；清单排除自身，发布记录不自包含。
