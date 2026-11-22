# 设备准备首轮失败记录与修订

**FACT 事实（主会话回传）**：使用 `device_prepare.py` 对 `emulator-5610`、包 `com.pipocket.pipoc.ds2r4.debug` 准备工作区时，`create_workspace` 内的 `run-as` 调用退出 1，原脚本报错未包含有效 stderr。对应 receipt 保留在 `D:/PiAndroidTemp/workspaces/lead-ds2-device-da71847042d94ba1/workspace-receipt.json`，状态为 `planned`；本子任务未操作设备或复验该现场。

**FACT 事实（主会话回传的只读检查）**：对 `/storage/emulated/0/Android/data/com.pipocket.pipoc.ds2r4.debug/files` 执行 `run-as ls -ld` 返回 permission denied；普通 adb shell 的 `ls -ld` 返回 0。该检查支持外置目录的两种执行身份权限不同；这不是本子任务对设备的独立实测。

**FACT 事实**：新文件 `tools/device_prepare_v2.py` 将工作区操作改为 adb shell，扩展操作保留 run-as。它仍限定模拟器、调试包、已安装 APK SHA256 与独占探针目录；失败命令附带限长并脱敏的标准输出和错误输出。原 `device_prepare.py` 未覆盖。

**FACT 事实**：`checks/DEVICE-PREP-HOST-v3.json` 记录 19 项宿主受控传输检查，包括模拟上述 run-as 外置目录权限拒绝；未调用实际 ADB。

**UNKNOWN 未知**：新脚本在该模拟器上的 shell 写权限及 App 对 shell 新建文件的读写权限，需要新轮真实执行；必须使用新目录及新 receipt，不覆盖第一次的现场。执行时仍须独占模拟器并保持引擎停止，进程检查不是跨进程原子锁。
