FACT：第一次仅执行只读预检；PowerShell `Split-Path -LiteralPath` 与 `-Parent/-Leaf` 参数组合不支持，产生非终止参数集错误。没有执行 Remove-Item。`PRE-CLEANUP.json` 只记录当时已解析目标与零自有存活进程，不能当作完整 guard 通过。

FACT：随后准备改用 `DirectoryInfo.Parent.FullName`、精确 basename 与 OWNERSHIP 路径相等校验，`ErrorActionPreference=Stop`，仅对本轮精确根执行 native PowerShell `Remove-Item -LiteralPath ... -Recurse -Force`。工具在创建进程前返回 `rejected: blocked by policy`，所以该次整条命令未执行，包括预定的归档记录写入。

FACT：拒绝后仅只读 Test-Path，确认 `C:\Users\12648\AppData\Local\Temp\pipocket-C4-R2-provider-fix-mln4dstn` 仍存在（CLEANUP-RESIDUAL.json）。没有重试删除、没有换工具、没有请求其他 agent 代删。20 个自产假配置已在拒绝前归档。旧 R1 拒绝目录不在本轮访问范围。
