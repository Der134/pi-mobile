# 在新副本重放本轮脚本修复

**FACT**：补丁前置是封存的 `F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R2/`，其 SHA256.json 自身为 `c7fcc5020a73a4c43f77528e04dbadb26179bf0dcedd8b3275cc54b76be7bc52`。先逐项验证其 63 个成员；本轮前后均独立双读，结果见 INPUTS.json/FINAL-CHECKS.json。

1. 在系统 TEMP 创建全新唯一目录，将完整 DS2-R2 复制到其 `candidate/`。不要修改原件、旧交付、旧 TEMP 或共享 App。
2. 从新 `candidate/` 运行 `git -c core.autocrlf=false apply --check <本交付绝对路径>/patches/ds2-direct-vs-r2.patch`，成功后才执行同参数的 apply。逐项复核 PATCH-VERIFICATION.json 的 8 个后像 SHA256；`files/` 是增量后像，不含未改动的传输/夹具依赖。
3. 将测试子进程 TEMP/TMP 指向自己的新目录；在复制的 `candidate/tests/` 以同一 Python 执行 `python -B -X utf8 run-ds2r2-cases.py`。这会把旧套件的结果 JSON 写入副本，不能在封存原件执行。
4. 在完整副本执行 `python -B tests/test_safety_closeout.py --out <candidate 外、自己的全新绝对TEMP子目录>`；该入口拒绝已有输出路径和副本树内输出，包含 6 个修复场景及 8 个输入/证据路径门。
5. 输出独立存档后，只清理自己本轮的唯一 TEMP 并复读；拒绝即停，不换方式重试。重放不得调用真实 ADB、模型或付费端点。

**FACT**：本轮的 fake transport 不代表设备；以最终 APK 做实际 phone/tablet 验证仍由父任务统一负责。PowerShell 签名/策略未在本子任务改动，以上 Python 入口不宣称解决任何已被拒绝的脚本调用。
