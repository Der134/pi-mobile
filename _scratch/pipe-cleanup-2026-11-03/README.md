# 退出末帧后的 Broken pipe 修复证据

FACT：本轮生产修改仅 pipocket/app/lib/engine_service.dart；测试修改为 app/test/runtime/engine_lifecycle_test.dart；新增证据与设备夹具位于本目录。相较上一轮 68 个生产源文件快照，仅 engine_service.dart 哈希变化（cleanup.json）。SessionManager、UI、TODO、CHANGELOG 未改，未提交 git（final-verification.json）。

## 原因与最小修改

FACT：此前真实进程测试先等 exitCode 再 stop，遗漏末帧完成但退出通知尚未到达的窗口。新增 DelayedExitProcess 保留真实 stdout / stderr / stdin 与真实子进程，仅将退出通知延迟 300ms。修改前两个测试均失败，真实 Windows 管道报 SocketException errno=232，并出现异步写错误（red.log）；此前 Android 现场 errno=32，见 ../device-1b-2026-11-03/failure-device-audit.jsonl。

INFERENCE：末帧到达时子进程已关闭或正在关闭输入端，stop 写 abort 的异步失败由 stdin.done / close 上报；同步 writeln try/catch 无法处理异步错误，close 的失败又阻断 marker / FGS 清理。真实管道 RED 与旧现场支持这一调用链；不同退出时序仍可能产生其他 IO 错误。

FACT：最小修改为：

- engine_service.dart:515-517：绑定进程时立即观察 stdin.done，避免异步错误在 cleanup 开始观察前成为未处理异常；cleanup 仍通过 close 获取其结果。
- engine_service.dart:1117：代际缓存的是归一后的 _closeInput future，预期关闭错误不会作为永久失败结果被 forceReset 重用。
- engine_service.dart:1120-1128：只在 g.exitSeen=true 且为 SocketException 特定错误码时接受关闭：Windows 109/232，非 Windows 32；其他异常原样抛出。只有确认进程退出后才能到达该清理阶段。
- forceReset 业务无改动；保留原有清理重试、代际与 3s 预算。

## RED → GREEN

FACT：先新增 real_pipe_tail_stop、real_pipe_tail_force_reset 并实际执行；修改生产实现前两项失败，修改后两项通过。后者在真实管道收尾后有意使 marker 删除失败一次，检查 stopping → forceReset → stopped → 再次 start。unknown_stdin_close_error_keeps_stopping 确认 errno=5 未被吞掉。

```text
python pipocket/tools/run-runtime-tests.py --plain-name real_pipe
RED: 00:01 +0 -2: Some tests failed.
Actual: 清理未完成：SocketException ... errno = 232
GREEN: REAL_PIPE reset=false tail=received stopped restart=ok
       REAL_PIPE reset=true tail=received stopped restart=ok
       00:02 +2: All tests passed!

python pipocket/tools/run-runtime-tests.py
00:38 +49: All tests passed!
TEMP_CLEANED

# cwd=pipocket
powershell -NoProfile -ExecutionPolicy Bypass -File tools/run-logic-tests.ps1
逻辑测试：56/56 全部通过

# cwd=pipocket/app
F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe analyze
Analyzing app...
No issues found!
```

FACT：原始输出为 red.log、green-target.log、runtime.log、logic.log、analyze.log。最初逻辑/analyze 命令因报告相对路径写错而未启动，改为绝对日志路径后实际执行成功；未将未执行计入通过。

## 真机复验

FACT：独立 com.pipocket.probe1b、真实 ARM64 Node 固定 JSONL 响应、生产管理器原样复制，无 INTERNET 权限、不含 pi.tgz/npm.tgz、不带凭证。APK SHA-256=4cee4e186e80a9c45bbe9134f40b8c4dc0b80cd7d1ec57c200a7ba917786bde4；构建 73.0s 成功；构建产物、存档、实装 APK 哈希一致，ZIP CRC 通过（build-4.log、apk-verification.json、installed-apk-verification.json）。

FACT：device.py install 成功；device.py suite 点击后外部驱动因系统权限窗口触发前台安全门退出、停止输入，App 内部套件继续运行。回到测试包后 device.py collect-suite 收集并断言 **8/8、modelCalls=0**。每次点击前重新 dump，记录按钮 enabled/bounds，截图 3200×2136；未使用系统返回键。

FACT：六组 1B/启停原有场景全部通过；exit_tail 从旧 6/7 的失败转为通过：22787ms 末帧完成请求，22802ms 已完成 stopped / marker 删除；tail_force_reset 于 22998ms 确认仅受控 marker 删除失败、22999ms stopping、23006ms forceReset 恢复，随后新子进程成功启动并停止。见 device-audit.jsonl:179-235、suite-result.png、suite-services.txt。

FACT：新增复位场景的失败点是受控 marker 删除失败，不宣称在真机上恢复“仍然缓存原始失败 close 的旧版内存对象”；新实现先归一预期 pipe 关闭，复位重试不会再次遇到该缓存错误。本地对应真实管道测试和 Android 固定响应进程均验证新实现。

FACT：额外 device.py inspect-start / inspect-stop 对真实原生 FGS 检查通过：启动 isForeground=true，停止后 dumpsys 为 (nothing)，进程退出、marker 删除（fgs-running.txt、fgs-stopped.txt、截图）。

FACT：device.py remove 成功；closeout.py final 确认测试包卸载、12 个观察到的子进程均不存在、测试服务为 0。正式包仍原 SHA-256=60c6f7c41998f9a18e3fb3f85ec93304f98d118f1dbec6ef5a6b35c2037eca2c；未读写/清除正式包用户数据，未调用模型。系统临时构建镜像已删除（cleanup.json）。

## 剩余边界

UNKNOWN：正式生产 UI 的触摸链路、真实 pi 的全部退出方式没有验证；需要后续独立数据环境加载原 UI / pi 的专项检查。此次真机证据限于固定响应子进程和受控管理器场景。

UNKNOWN：其他操作系统或设备是否返回不同管道错误码，需要对应平台的实际异常证据；当前不扩大忽略范围，未知错误仍显式失败并保持 stopping。

INFERENCE：本次教训是必须覆盖“stdout EOF 末帧已交付但 exit 通知未到”与真实 stdin 异步错误，不能仅用先等待 exitCode 的测试代表该窗口；已通过实际 RED 固化。按本轮范围不修改规则文档。
