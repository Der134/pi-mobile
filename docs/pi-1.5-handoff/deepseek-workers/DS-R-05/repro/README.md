# repro/：DS-R-05 的 DS6 R1 返工复核脚本

- 60-ds6r1-identity.py：R1 清单两遍/未列文件
- 70-device-readonly.ps1：用户授权后的只读设备身份查询（adb devices -l/getprop/wm size/dumpsys window）；无输入/安装/设置/采集
- 71-ds6r1-verify.py：归档哈希复算、dump 计数、树哈希、R1 日志映射、R0 历史、旧交付/R3b、设备证据、ops、UI/OPEN/REPORT/清理
- 72-ds6r1-verify2.py：ARCHIVE-HASHES 13 条回源、tests 树 13 文件、R1 日志、设备探针日志、清理控制台、OPEN-ITEMS notes

只读 F: 固定归档/R1/R0 交付；路径按本轮 D 根适配。
