# REPLAY：DS-R-04 / DS5 阶段A 独立复核

命令经 D:/PiAndroidDispatch/pi-1.5-independent-reviewer-20261106/Run-DS-R.cmd；
本轮 D 根 D:/PiAndroidTemp/workspaces/DS-R-20261106155839-1edc（归档后已删，见 CLEANUP.json）。
DS5 交付、FINAL16、pi-official.tgz、keystore 等只读。

## A. 交付身份
repro/50-ds5-identity.py -> manifest sha aa875c83…；191/191 两遍匹配；0 缺失/未列（除 SHA256.json+DELIVERY-VALIDATION.json 两个声明排除）；磁盘 193。

## B. 输入与交付内输入
repro/51-ds5-evidence.py -> 派发包 66/66 (manifest d5ef96b9…)；source zip 7deca59b…；baseline APK 59617510…；DS4 ZIP ddbd6a22…/82 members；DS4 patches 4fc5d6dc…/631391a7…；DS1 receipt 7923a87f…；官方构建三入口；release APK ca0176ef…；keystore 03d10758…；key.properties f6a2e18a…。

## C. APK/资产/组合
repro/52-53-58 -> source pi=0b38ddf1…/6,422 成员；asset17=74b423ee…/15,064,769 B/6,422 成员；与 source diff=6 改/5 增/5 删（3 bundle 改+5/5 chunk 交换、2 runtime 模块、provenance），其余 6,411 相同；asset17 bundle 82/82 与 DS4 ZIP 逐字节相同。
APK=11a781ea…/192,886,441 B/644 成员/testzip OK；aapt2=ds5precheck.debug vc253 v1.4.4-debug arm64；apksigner=CN=Android Debug cert b6cde0ba…；内 pi=asset17/npm=cb7359b4/manifest17/lens=de3ce946。

## D. 独立宿主运行
按 APK 内 pi.tgz 解出 6,422 文件：node dist/bundle/cli.js --version => 1.5.0 exit0；--help exit0（真实 pi 用法）；package.json @earendil-works/pi-coding-agent 1.5.0。
按 APK 内 npm.tgz 解 npm 核心：node npm/bin/npm-cli.js --version => 11.19.0 exit0；六扩展版本 2.15.0/2.15.0/4.4.8/0.22.0/0.84.0/0.46.0。
source patch 对 sealed pi-official.tgz 独立 check/apply=0，4 个 after-image 哈希与 DS4 记录一致；runtime 两模块在 asset17 中的实际哈希等于 DS4 after-images。

## E. 恢复/清理/扫描
release APK badging/signature 复核；CLEANUP native rd /s /q 精确路径，pre 56,553 文件/3.89 GB，postAbsent+re-read true；当前 D 根不存在。
OPERATIONS 69 条无 adb/网络；交付扫描无私有密钥/keystore/key.properties；sk- 仅假阳性。

## F. 未独立重跑
- official build（exit0/0.636 s）与 repack baseline reproduction（b1d98f42+01df7560→0b38ddf1）：输入在 F: 固定归档且 INPUTS 已登记；我改为独立验证输出（asset17 组合与 DS4 bundle 82/82 相同）。
- flutter build/dart analyze/pub get：证据回读，未重跑（APK 字节与内资产已独立核对）。
