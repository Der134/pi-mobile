# 1B 真机隔离验证准备（2026-11-03）

FACT：设备 `02888C1205441540` / `25053RP5CC` 可连接。用户确认空闲后，前台安全门读到 `com.pipocket.pipoc`。正式包基线为 v1.4.4 / 253，APK SHA-256 为 `60c6f7c41998f9a18e3fb3f85ec93304f98d118f1dbec6ef5a6b35c2037eca2c`，见 formal-package-before.txt / formal-apk-before.json。

## 隔离边界

FACT：独立包名 `com.pipocket.probe1b`，debug 测试签名；最终 APK 无 INTERNET 权限，不含 pi.tgz/npm.tgz，不带用户凭证。仅内嵌已有 ARM64 Node、其动态库与本地固定响应脚本。固定脚本遇到 prompt/steer/follow_up 会记录 MODEL_FORBIDDEN 并退出。APK badging、权限、ZIP 完整性与 SHA-256 见 apk-verification.json / apk-badging.txt / apk-permissions.txt。

FACT：68 个生产 Dart/原生源码文件逐字节复制且未改写，见 source-manifest.json；本轮新增 probe_main.dart / fixed_engine.cjs 和临时副本的构建、资源清单适配。正式源码、TODO.md、CHANGELOG.md 保持不变（preinstall-verification.json）。

FACT：专用控制界面执行管理器与真实 Android 子进程/FGS 检查，不替代生产 ChatPage、会话卡片或目录选择器的实际触摸和像素验收。控制脚本每次点击前重新 dump；前台不是目标包时立即退出，不抢屏；不使用系统返回键。

## 构建

FACT：遵循本机环境变量：GRADLE_USER_HOME=`F:\Gradle`，JAVA_HOME=`C:\Program Files\Java\jdk-22`，ANDROID_HOME=`D:\Android\sdk`。

FACT：最初两次构建被迁移后遗留的 Android Studio `.home` 缺失阻断（build-1.log / build-2.log）。build.py 只给构建子进程使用临时 LOCALAPPDATA，明确保留原 Pub/Gradle 缓存，未改用户全局配置。release 命令与可调试测试变体的输出名称不一致（build-3.log）；改为明确的 debug 构建后成功（build-4.log）：

```text
flutter --no-version-check build apk --debug --no-pub --target lib/probe_main.dart --target-platform android-arm64 --build-name 0.0.1-probe --build-number 1
Running Gradle task 'assembleDebug'... 87.9s
Built build\app\outputs\flutter-apk\app-debug.apk
```

FACT：测试入口单独 dart analyze 输出 `No issues found!`。成品 `pipocket-probe1b-debug.apk` 为 89,388,853 字节，SHA-256=`5da258cbcfbcdaaf50e5763f92b12e29e9fb1c1941f2243492d09f145584b4d9`；存档副本双次读取哈希一致，ZIP CRC 校验通过。

## 当前设备结果

FACT：安装失败，系统返回 `INSTALL_FAILED_USER_RESTRICTED: Install canceled by user`；未继续绕过设备限制，也未修改系统安全设置。原始错误见 device-actions.jsonl。本节记录的是安装阶段，**七组设备检查尚未运行**，不得称真机通过。

UNKNOWN：需用户允许本次测试包安装后，才能验证真实设备上的 A/B 会话串行、启动与工作区交错、重启与保存交错、重命名中停止、兜底重启中停止、停止中排队启动、退出末帧，以及系统 dumpsys 的 FGS 存在/消失。对应代码见 probe_main.dart。

## 后续执行入口

```text
python _scratch/device-1b-2026-11-03/device.py install
python _scratch/device-1b-2026-11-03/device.py suite
python _scratch/device-1b-2026-11-03/device.py inspect-start
python _scratch/device-1b-2026-11-03/device.py inspect-stop
python _scratch/device-1b-2026-11-03/device.py remove
```

FACT：install 会重新核验存档 APK 哈希和包名，并通过前台安全门；脚本不会安装正式包。后续应在卸载前拉取测试日志、校验设备所装 APK 哈希，在卸载后复核测试包/子进程/服务无残留及正式包版本和哈希不变。

## 用户允许安装后的最终结果（2026-11-03 18:08）

FACT：以上“安装失败 / 尚未运行”为历史阶段。用户允许 USB 安装后重试成功；最终七组真机受控检查为 **6/7**，模型请求计数 **0**。真实 ARM64 Node、生产管理器和原生前台服务运行于独立测试包；不能据此宣称生产界面全部通过。

| 分类 | 用例 | 结果与最终状态 | 原始证据 |
|---|---|---|---|
| FACT | serial_A_B | B 等待 A；最后 session / desired / effective / 子进程逻辑 cwd 均 B | device-audit.jsonl:17-30 |
| FACT | start_workspace | 启动中 canStart=false；spawn 保持 A，进入工作区后 runtime / desired 为 B | device-audit.jsonl:31-54 |
| FACT | restart_save | 外部重启使旧操作取消；旧进程退出，新进程 spawn B，desired / effective 均 B | device-audit.jsonl:55-90 |
| FACT | rename_stop | 重命名取消；stop 后不恢复旧会话，不启动替代进程 | device-audit.jsonl:91-118 |
| FACT | fallback_stop | 外部 stop 胜过兜底 restart；保存 B，effective=null，只有原进程 | device-audit.jsonl:119-148 |
| FACT | stop_start | stopping 时共享 canStart=false；旧进程退出后新进程存活 | device-audit.jsonl:149-178 |
| FACT | exit_tail | 无换行末帧完成 pending，但随后 stop 因 Broken pipe 失败；残留 stopping / FGS / active marker | device-audit.jsonl:179-193；tail-failure-services.txt；failure-marker.txt |

FACT：日志里的“start button disabled / both views start disabled”断言实际读取的是管理器共享 canStart/isBusy；它不是生产双页面按钮的触摸或渲染验收。测试控制页的按钮点击、enabled 和 bounds 见 device-actions.jsonl、suite.xml、fgs-start.xml、fgs-stop.xml；截图尺寸均 3200×2136。

FACT：首轮外部驱动在通知权限弹窗出现时因前台包名安全门退出，没有继续输入；已经启动的 App 内部套件继续执行并写出 6/7。最终结论取自内部原始日志与系统服务记录，不能将驱动退出误记为七组未执行或全通过。

### 新发现：退出末帧后的停止清理失败（未修复）

FACT：时序为 24507ms 末帧完成请求 → 24510ms stopping → 24517ms 子进程 code=0 → 24525ms stop 抛出 SocketException Broken pipe → 24527ms 再次 cleanup 同样失败。系统随后仍有 isForeground=true，engine_active 文件仍存在（failure-device-audit.jsonl:188-193、tail-failure-services.txt、failure-marker.txt）。

FACT：代码在 pipocket/app/lib/engine_service.dart:1093 尝试写 abort，:1114 等待缓存的 stdin.close()；_stopInternal :1026 先等待进程清理，后于 :1040 / :1044 清 marker / FGS；失败经 :1064-1068 保持 stopping 并抛出。上述顺序解释了进程清理异常会阻断后续附属清理。

INFERENCE：最可能为子进程即将退出时写 abort，异步管道写失败在 stdin.close() 上报；同步 writeln 的 try/catch 不足以处理此错误。当前包装异常只保留 _stopInternal 堆栈，需新增针对真实 pipe 的 RED 或保留内层堆栈，才能精确确认异常来源；不能将该推断写成已证实根因。

INFERENCE：暂列 P2、新问题：受控退出窗口下停止失败且保活残留，尚无高频或数据丢失证据。建议最小修复方向是：已确认进程退出时区分预期的已关闭输入管道错误与未知清理故障，并确保 marker / FGS 的有界清理仍可执行；不应无条件吞掉全部 IO 异常。生产代码本轮未修改。

UNKNOWN：forceReset 是否会反复复用失败 stdinCloseFuture 尚未设备验证；:996 仅清 cleanupFuture、:1114 保留 stdinCloseFuture 是风险依据，需要对应失败后复位测试。

### 独立 FGS 检查与收尾

FACT：保存失败现场后仅 force-stop / 重启测试包；这是夹具复位，不算失败用例转绿。随后正常启动 PID 24251，dumpsys 见 isForeground=true，marker 存在；正常 stop 约 368ms 返回，进程 code=0、marker 删除、dumpsys 为 (nothing)。见 device-audit.jsonl:194-211、fgs-running.txt、fgs-stopped.txt、fgs-running.png、fgs-stopped.png。

FACT：实际命令与结果：

```text
python _scratch/device-1b-2026-11-03/device.py install
  Success（用户允许安装后重试）
python _scratch/device-1b-2026-11-03/device.py suite
  外部驱动因权限窗口安全门退出；内部 suite-done passed=6 total=7 modelCalls=0
python _scratch/device-1b-2026-11-03/reset_probe.py
  已保存现场；仅测试包 force-stop / relaunch
python _scratch/device-1b-2026-11-03/device.py inspect-start
  fgs-confirmed pid=24251，exit 0
python _scratch/device-1b-2026-11-03/device.py inspect-stop
  fgs-stopped，exit 0
python _scratch/device-1b-2026-11-03/closeout.py installed
  build_and_artifact_match=true installed_zip_test=OK，exit 0
python _scratch/device-1b-2026-11-03/device.py remove
  uninstall Success；probe_installed=false，exit 0
python _scratch/device-1b-2026-11-03/closeout.py final
  probe_services=0 probe_processes=0 formal_apk_unchanged=true，exit 0
```

FACT：收尾脚本第一次因 Windows 默认 GBK 解码中文日志失败，明确指定 UTF-8 后复跑通过；该次失败不涉及设备状态写入。正式包仍 v1.4.4 / 253、lastUpdateTime=2026-10-29 00:09:58、SHA-256 与初始一致。测试包已卸载、10 个观察到的子进程 PID 均不存在，测试服务无残留；正式包数据没有进行读写、清除、卸载或替换。见 final-verification.json、formal-package-after.txt。

FACT：本轮设备验证前的本地回归结果为 runtime 46/46、logic 56/56、dart analyze No issues found；已回源复核 ../session-1b-2026-11-03/runtime-final-2.log、logic-final.log、analyze-final-2.log。本轮验证阶段 68 个生产文件哈希未变化，未重复跑同一套本地回归。TODO / CHANGELOG 哈希未变化，HEAD 仍 94c8dcc，未提交 git（final-verification.json）。

UNKNOWN：正式 ChatPage 跨页触摸、真实 pi 进程及真实模型的行为没有验证；本轮只覆盖专用界面驱动的真实 Android 运行时受控场景。若要判定生产 UI，需要独立数据环境下加载原 UI 的后续测试；模型调用继续禁止。

INFERENCE：可复用教训是“子进程退出”与“stdin.close 成功”不是同一个断言；假 Process 的成功 close 会遗漏真实 pipe 的异步写错误。后续修复应先增加该 RED。本轮只记录证据，不改规则文档或扩大补丁范围。
