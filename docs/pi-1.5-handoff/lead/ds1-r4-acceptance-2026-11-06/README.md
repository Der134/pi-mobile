# DS1-R4接收及leader小修交接

**INFERENCE 推断**：DS1-R4宿主Job必需调度范围接收。使用[REVIEW.md](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/REVIEW.md)及IDENTITIES.json锁定范围/字节，原封存不覆盖。

- [DS5完整任务更新](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS5.md)：可用本包新入口调度安装类单例；其他集成门仍有效。
- [DS1收尾通知](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS1.md)：无需为这些小错再做一轮重型交付。
- [DS-R定向复审任务](D:/PiAndroidDispatch/pi-1.5-ds1-r4-receipt-20261106/DS-R-followup.md)：仅审leader窄修与关闭依据，不重做整套资产。

每次命令走本目录Run-DS5.cmd或Run-DS-R.cmd，先Verify-Environment.py；本包耐久只读，带输出脚本复制到自有D任务树。files/是后像，五补丁相对DS1-R4，不叠到旧R3；新增Get-DS1ResidualCandidates.ps1必须与两复跑脚本同目录。原R4入口与leader后像hash不同，不混用证据。恢复作者脚本预期路径时可将同一入口字节复制为Run-IsolatedHostCase-R4.ps1，并核hash。

**UNKNOWN 未知**：完整九文件、设备/性能及最终发布仍需对应证据。DS2/DS3当前任务不变，DS4已接收范围不变；DS6仍仅阶段A先行。本包不是新的App/源码全集。
