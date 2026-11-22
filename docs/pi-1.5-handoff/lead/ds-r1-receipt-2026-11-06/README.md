# DS1–DS4新交付复审后的完整续做派发（2026-11-06）

**FACT**：本次对四份交付回源核验，清单成员双读均匹配；DS1隔离入口与DS3验收脚本尚不能接收，DS2局部原始证据接收但五工具只有错误，DS4运行增量可作为条件接入输入。完整依据及小修范围见 [REVIEW.md](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/REVIEW.md)。

| 派发 | 当前职责 |
|---|---|
| [DS1-R2](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS1.md) | 入口失败退出/精确一例、自己进程树硬超时与后续无写入；修封存绑定 |
| [DS2-R2](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS2.md) | CLI发现/项目workspace/13工具、动态激活、恢复终态、默认资源、lens notice及最终夹具归档 |
| [DS3-R2](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS3.md) | 断流未知门、同阶段恢复重发、超时降级、原PID退出、截图后换卡及真正到达目标门的反例 |
| [DS4-R2](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS4.md) | SDK真实调用/类型、具有区分力的registry更新测试、原反例机制和范围更正 |
| [DS5接收更新](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS5.md) | 条件接入DS4运行字节做隔离测试；保留最终组合、资源、版本/签名与恢复配对门 |
| [DS6接收更新](D:/PiAndroidDispatch/pi-1.5-r1-review-20261106/DS6.md) | 阶段A采集可先行；阶段B等最终包及合格脚本，当前新C/D/E停用 |

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，思考开启，有档位时最高可用，实际不可见写UNKNOWN；DS6还需真实图像查看工具。每份文件都已包含前次完整约束和本轮任务，可独立复制，首部新条件优先；不要把旧版和新版叠成互相冲突的指令。

## D盘入口

```powershell
& 'D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Run-DS1.cmd' python -X utf8 -B 'D:\PiAndroidDispatch\pi-1.5-r1-review-20261106\Verify-Environment.py'
```

按worker替换DS编号。每条实际工具命令都用对应入口；复杂操作写自己的D盘脚本，经入口启动。TEMP/TMP/TMPDIR为D:/PiAndroidTemp/temp，工作目录为D:/PiAndroidTemp/workspaces下本轮唯一nonce目录。F盘固定输入/历史证据仍只读，最终worker证据按任务归档到F盘新handoff。包依赖该本机工作区，不包含完整源码/全部历史输入。

**FACT**：本包包含DS1退出/selector小修候选及其有限检查、DS2更正派生汇总、DS3可复跑受控反例、DS4机器可读勘误；原封存不改。小修候选尚未证明完整进程树隔离。反例中的PASS是旧验收逻辑接受了不合格样本，不能拿作产品通过。

**UNKNOWN**：最终App、同包平板/手机、完整13工具/SDK消费者和正式覆盖恢复尚需对应实证。当前仅有平板使用条件；134行原表不变。包与入口检查不提升产品验收状态。
