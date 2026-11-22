# leader 本轮小修

**FACT**：原DS1/DS2/DS3封存交付与共享pipocket均未改。下列是待合入的新窄补丁；VERIFICATION.json列逐文件完整前后SHA256，check/apply均0且后像逐字节相符。

| 补丁 | 前置 | 改动 | 已执行验证 |
|---|---|---|---|
| DS2-R1-small.patch | DS2-R1产品后像 | lens错误包装保留原堆栈，保留恢复提示 | 实际EngineSetup.ensureLens入口红exit1→绿exit0；dart analyze No issues found |
| DS3-R1-small.patch | DS3-R1交付根 | 整数时间戳、随包fixture、abort样本文件名、wrapper模块路径与封存输出保护 | 实际归档bind_round红→绿；18/18、0真实子进程设备调用；归档9断言；wrapper AST零错及相应Python模块动作通过 |

**FACT**：DS2实际入口测试源码为上级LENS-STACK-TEST.dart；输出STACK-red/green.*。DS3证据为TIMESTAMP-RED-GREEN.json、WRAPPER-ENTRY-CHECK.json、WRAPPER-negatives-final.json、WRAPPER-module-green.json、WRAPPER-AST.json。PowerShell wrapper本身没有执行，不冒称执行策略已解决。

**FACT**：wrapper的negatives/archived-probe现在要求-OutPath为封存目录外、未存在的绝对文件路径，父目录须先由调用者在自己的TEMP建立；相对Config仍按交付根解释，和原说明一致。恢复调用者工作目录和PYTHONPATH。只修原范围，不证明核心身份安全门已通过。

**UNKNOWN**：整套最终组合logic/runtime、设备与最终APK尚未重跑；DS1共同锁、DS2/DS3核心脚本问题仍按上级拒收门执行，不能仅据这些小修启动DS6。DS5合并DS1/DS2的engine_setup.dart时须逐块处理，禁止整文件互相覆盖。

**FACT**：生成脚本首次发现negatives.py无末尾换行而本轮编辑多加换行，导致首版组合diff格式失败；已恢复原末尾字节后重制补丁。此为leader制补丁错误，未归因worker；最终VERIFICATION.json记录成功check/apply与后像。
