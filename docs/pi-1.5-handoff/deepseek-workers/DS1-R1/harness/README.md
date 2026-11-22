# DS1-R1 cross-process settings-lock harness (durable entry)

本目录是 DS1-R1 的耐久复跑入口：不硬编码任何 TEMP 路径，全部输入通过参数显式传入；
预检失败会打印 PREFLIGHT-FAIL 并 exit 2，不会继续跑（旧 DS1 版把已删除的 worker TEMP 写死在
orchestrate.py 里，无法作为复跑入口 —— leader 复审 FACT）。

## 需要准备的输入（全部来自持久交付物）

1. --node：真实 node（Windows 主机实测 v24.21.0）。helper 通过 createRequire(piCli)
   解析 pi 资产自带的 proper-lockfile。
2. --pi-cli / --pi-sm：把 W3 的 pi.tgz（sha256 65fb4a06...）解压后的
   pi-apk/dist/cli.js 与 pi-apk/dist/core/settings-manager.js。
   proper-lockfile 必须能从 --pi-cli 的祖先目录解析到，预检会实际查找。
3. --runtime-red：C3/fixed-npm.tgz（sha256 44fdbe62...）里
   npm/node_modules/pi-powerline-footer（index.ts = 17a0223e...，修复前 lockless 写者）。
4. --runtime-green：同一个包 + DS1-R1 product-powerline-common-writer.patch
   （前置 006a9b6d...，后像 ffb03250...），作为真实 powerline 写者。
5. --lock-dart：DS1-R1 交付的 files/app/lib/settings_file_lock.dart
   （脚本从 const String settingsLockProgram = r""" 提取 helper 程序，用于 helper-budget 场景）。
6. --work：可写工作根（cases/logs 在这里创建；建议专用 TEMP）。
7. --out：结果目录（默认 <work>/checks）。
8. --app-dir：默认本目录 app/；app/src_patched/ 是产品 config_store.dart +
   settings_file_lock.dart 的逐字节副本（夹具用生产同样三块复跑 App 持锁读改写）。

## 运行

    python -X utf8 "<DS1-R1>\harness\orchestrate.py" ^
      --work "%TEMP%\ds1r1-harness-<stamp>" ^
      --node "D:\Programs
odejs
ode.exe" ^
      --dart "F:lutter-sdkin\cache\dart-sdkin\dart.exe" ^
      --pi-cli  "<解出 pi.tgz>\pi-apk\dist\cli.js" ^
      --pi-sm   "<解出 pi.tgz>\pi-apk\dist\core\settings-manager.js" ^
      --runtime-red   "<解出 fixed-npm.tgz>
pm
ode_modules\pi-powerline-footer" ^
      --runtime-green "<同包 + 已应用 powerline 补丁>\pi-powerline-footer" ^
      --lock-dart "<DS1-R1>ilespp\lib\settings_file_lock.dart" ^
      --out "%TEMP%\ds1r1-harness-out"

场景键：red、three-pl-app-pi、app-vs-pi、app-read-under-lock、seq、two-app、lock-timeout、
stale、corrupt、write-failure、blocked、protocol、project、timing、helper-budget。空 = 全部。

## DS1-R1 修掉的判据

- lock-timeout（R2）：旧版只查 exit==1 + SettingsLockException 字符串。DS1 历史 TEMP 里
  App 在 holder 释放约 21 秒后才失败（app collect.seconds=30.485，holder 9000ms），旧判据仍报
  failed_while_locked:true。新版同时断言：失败时 holder 进程仍活着、release flag 尚不存在、
  .lock 目录仍存在、失败耗时 <=12s（helper 自己的 5s 锁预算），并保留“释放后重试成功”的恢复检查。
- helper-budget（新增，R2 纯 helper 层）：真实 holder 持锁时直接启动 node -e <settingsLockProgram>，
  不关闭父端 stdin，断言 helper 在 4-9s 内自行 exit 2、stderr 指出锁冲突、文件逐字节不变、
  holder 的锁目录仍在、holder 进程仍存活；释放后 App 重试成功。
- stale：stale=10000 的语义是“后继竞争者在该阈值后检测并回收”，不是锁目录 10 秒自动消失；
  断言锁目录在失败尝试后仍存在，10.6s 后的下一竞争者成功回收。
- timing：samples_seconds（Dart 进程端到端）与 helper_ms（helper 端到端）分开记录，
  不得混称同一次 5 样本。

## 证据位置

--out/harness-results.json：config、每个场景的 ok/checks、operations（每次 run/spawn/collect 的
argv/cwd/exit/seconds/stdout/stderr 尾部），以及 helper 程序 sha256。cases/logs 保留原始夹具输出。
