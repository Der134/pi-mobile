# REPLAY：DS-R-05 / DS6 R1 返工复核

命令经 D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/Run-DS-R.cmd；D 根 D:/PiAndroidTemp/workspaces/DS-R-20261106161157-76f1（已删，见 CLEANUP.json）。

## A. 身份
repro/60-ds6r1-identity.py -> 62/62 两遍匹配；63 文件=62+SHA256.json；manifest sha 7d35b2d3…。

## B. 10 项返工
repro/71-ds6r1-verify.py / 72-ds6r1-verify2.py ->
- ARCHIVE-HASHES 13/13 回源匹配（5 dumps + latch + commands.jsonl + 3 DEBUG-SEMANTICS + launch.png；原图/缩略图分列）。
- dump 计数 5；5 份 dump 重算 3 窗口/43 节点/PiPocket 4/controller 1/status 38/app 5。
- 树哈希：script c46e7190…（51 文件）、tests f1132e05…（DS3-after-lead16-R3b/tests 13 文件）。
- R1 logs：8 记录/8 唯一名，stdout/stderr 哈希 0 不一致；R0 24 条 ops 保留，4 条 runner 记录哈希不匹配并按两条根因记录。
- 旧交付 36/36 行匹配、manifest 0a917401… 未变；accepted-scripts 51/51、fixture 931d38f6… 未变。
- CLEANUP：DS6-R1-20261106-155854-ycavsh，77 文件/792,251 B，absence reread true；当前无 DS6 前缀目录。

## C. 设备（用户本轮授权只读使用）
repro/70-device-readonly.ps1 -> adb devices -l：02888C1205441540 device product:violin model:25053RP5CC；emulator-5608 在线。
getprop：model 25053RP5CC / device violin / Android 16 / SDK36 / arm64-v8a / serial 一致；wm size: 2136x3200。
与 R1 的 DEVICE-STATE-R1（16:00:58）及 r1-probe-extended 日志一致；我只做只读身份查询，未输入/安装/改设置/采集。

## D. 未做
未运行 collect-preflight/任何 dump/screenshot/probe-state；采集轮仍归 DS6 且需 leader 决定；未触碰设备输入。
