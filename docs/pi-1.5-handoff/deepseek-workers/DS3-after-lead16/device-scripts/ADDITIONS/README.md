# ADDITIONS：DS3-after-lead16 新增设备案卷（叠加到 SEALED-DIRECT）

- 只新增两个文件：tools/ds3r1/lifecycle_extra.py、tools/ds3r1/cli_lifecycle.py；不改 sealed 既有文件。
- 安装：git -c core.autocrlf=false apply --check ../../patches/DS3-device-lifecycle-additions.patch 后 apply。
- 用法与证据要求见交付根 DS6-RUNBOOK.md；命令为 python -B -m ds3r1.cli_lifecycle case-c|case-d|case-e。
- 未在设备验证；不得把本目录自检当设备通过。
