# REPLAY：DS-R-03 / DS6 阶段A 独立复核记录

命令均经 D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/Run-DS-R.cmd；
本轮任务根 D:/PiAndroidTemp/workspaces/DS-R-20261106154350-416f（归档后已删，见 CLEANUP.json）。
DS6 交付、accepted-scripts、FINAL16 与派发包只读。

## A. 交付身份
python -X utf8 -B repro/40-ds6-identity.py；repro/41-ds6-identity2.py
-> manifest sha 0a917401...；36 rows；两遍 36/36 sha256/bytes 匹配；0 unlisted；磁盘 37=36+manifest。
PowerShell Get-FileHash 跨工具复算 36 行 -> mismatch=0。

## B. 固定输入与旧 APK
python -X utf8 -B repro/44-ds6-evidence.py / 45-ds6-evidence2.py
-> source zip 7deca59b.../427,334,154 B；APK 59617510.../192,885,617 B、testzip OK；
   5 个引擎内资产与源码解包成员逐字节相同；installed-base.apk 同哈希；libast_grep ea4964fa...。
repro/apkcheck.ps1（aapt2 dump badging / apksigner verify --print-certs）：
   package com.pipocket.pipoc.lead.debug, versionCode 253, versionName 1.4.4-debug, min24/target36；
   1 个 v2 signer, CN=Android Debug, cert SHA-256=b6cde0ba...e7ffc3；APK 仅 arm64-v8a。

## C. 平板可见性
从 checks/DEVICE-STATE.json 重算三次 adb devices stdout md5=3b2765aa...（逐字节相同）；
目标 serial 三次不在；emulator-5608 cmdline=-avd ds2r4 -port 5608 -no-window；
我未发任何 ADB 命令；另用非 ADB 的宿主 PnP 查询：ADB 接口=0、平板 PnP=0。

## D. 5 节点诊断原始复算
python -X utf8 -B repro/45-ds6-evidence2.py / 47-ds6-evidence4.py
-> FINAL16 内实际 5 份 layout dump（不是 6）；每份 3 窗口/43 节点：PiPocket 4 节点 active+focused
   bounds [0,0][3200,2136]；controller 1 节点 [1575,36][1625,46]；SYSTEM 状态栏 38 节点。
-> accepted-scripts/tools/ds3r1/layout.py:104-109 按所有 APPLICATION 窗口合计计数（1+4=5<8），
   latch 失败原因一致。App 源：ui/chat.dart:683-685、1091 Semantics；MainActivity.kt:46 FlutterActivity。
-> FINAL16/tablet 内无 dumpsys accessibility / accessibility_enabled / wm size / uiautomator XML 证据。
-> 5 份 layout sha256 与 launch.png 原始 sha256 见 logs/45、47。

## E. DS3-R3b 脚本树
python -X utf8 -B repro/42-ds3r3b-check.py / 43-ds3r3b-meta.py
-> accepted-scripts 51/51 匹配 SCRIPT-IDENTITIES（0 missing/extra/mismatch）；fixture 931d38f6...；
-> 自带 SHA256.json 42 行，6 个路径过期（cases/device/expectations/fakeworld/layout/session_probe），
   磁盘字节=SCRIPT-IDENTITIES；另有 9 个文件无旧清单行。
-> scriptTreeSha256 c46e7190... 复现：sha256(json.dumps({rel: sha256}, sort_keys=True)) over 51 files；
   authorTestsTreeSha256 f1132e05... 同配方 over DS3-after-lead16-R3b/tests 13 files。

## F. OPERATIONS/CLEANUP/ACL
-> 24 条 operations；交付 logs 覆盖最终日志；5 处旧尝试 sha 与现存字节不匹配（同名日志被覆盖）。
-> own task root 已删（我复读不存在）；4 个其他 workspace 目录在场未动；
-> .ds6-acl-20261106 仅 acl-report jsonl；repair REFUSED/fixed 0/rollbackCommands []；
   Get-Acl 只读确认 docs/pi-1.5-handoff owner 仍为 CodexSandboxOffline。
-> D temp 6 个 ds6r1-neg-* 空目录（mtime 05:47:16-21，0 条目）存在，DS6 未触碰。

## G. 未做
- 未发 ADB、未触碰平板/模拟器、未装包、未改 ACL、未调用真实模型、未读凭证。
- 未独立验证 DS6 的“看图”自述（交付无独立 artifact）；Phase B 真实截图目视仍是未来门。
