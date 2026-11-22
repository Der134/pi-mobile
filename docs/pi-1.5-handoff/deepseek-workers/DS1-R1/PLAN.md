# DS1-R1 PLAN — 共同锁补丁返工（leader 复审 R1/R2 两项缺口）

Owner: DS1-R1（DeepSeek 执行 worker；不自行批准、不发布、不改共享资产）
工作根（新系统 TEMP，唯一）：`C:\Users\12648\AppData\Local\Temp\pi15-ds1r1-20261105-192539`
共享只读：F:/workspace/pi-mobile/pipocket、docs/pi-1.5-handoff 既有输出、桌面 .pi、其他 worker 副本。
交付目录：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-R1/
基线：C3-R4/final-v2/candidate-source.zip sha256 9cba3213…（600 成员）+ 原 DS1 后像（durable，现文件哈希）。

## 前提（审查事实，回源见 DS1-REVIEW.md）
- R1：`_settingsIdleNoWriter` 只证明本 EngineService 无本地写者，不能证明外部 pi/powerline 不在写；
  `_startupSettingsTransaction` 的 `allowIdleFallback:true` 在 helper 依赖故障时裸写 shellPath/npmCommand，
  与真实 pi 持锁 interleave 后丢字段。
- R2：`settingsLockProgram` 在 lock 之前创建 readline；抢锁失败走外层 catch 只设 exitCode，不关 input ⇒
  5s 抢锁失败后进程不退出（7.068s 仍活），父端只能靠 30s 看门狗。

## 步骤与逐步判据
1. 固定输入哈希 + 新副本复建：C3 zip（testzip/路径安全/成员哈希）解出 → 覆盖原 DS1 后像（逐文件哈希对齐
   DS1/SHA256.json 的 afterImageSha256）→ 提取真实 pi 1.5.0 资产与固定 powerline 包；固定审查输入哈希。
   判据：所有输入哈希写入 INPUTS.json；DS1 后像 8 项哈希逐一匹配；缺口核对有原文。
2. 复跑两个红例（不修改原判据）：
   a) DS1-STARTUP-FALLBACK-TEST.dart（helper 依赖故障 + 真实 pi FileSettingsStorage 持锁 9s）→ 期望红：
      `unlockedWriteObserved=true`、7004ms 仍持锁、最终 shellPath/npmCommand 丢失、status=running、startError=null；
      同时记录实际锁目录存在、settings 字节、单调时间。
   b) DS1-REAL-PI-TIMEOUT-TEST.dart（有效 CLI + 真实 pi 持锁 9s）→ 期望红：Flutter 默认 30s 用例上限失败；
      另用 leader 提取的 DS1-LOCK-PROGRAM.cjs（sha256 ea0a1b22…）+ 真实 holder 直接复现 helper 抢锁失败后
      7s 仍活、stdout 空、stderr ELOCKED、文件未改；并记录“原 harness 的 failed_while_locked 在 holder
      已释放后才失败”的时间证据（旧判据错误）。
   判据：红例失败输出/观测 JSON 归档；不是只匹配异常字符串，而是读锁状态+字节+时间。
3. 设计并实现最小修正（不改无关功能）：
   a) settingsLockProgram 生命周期：readline/锁获取全部收进 try/finally；锁预算与清理预算分别记录；
      抢锁失败（ELOCKED/超时）时有界退出（不依赖父看门狗），且只释放自己获得的锁；
      require/读/写/协议/stdin 提前关闭/父退出各路径均有界退出；不改协议字段（保持与 App 侧兼容）。
   b) EngineService 退路：删除“本地 idle ⇒ 无第二写者”的推断。启动期写入（_ensureShellPath/_injectNpmCommand）
      一律严格走共同锁，失败即 start 失败（原字节不变、错误可见、不得 running）。
      安装前设置保存能力：只在**可证已安装态**下拒绝裸写；仅当 EngineSetup 明确抛“资产未安装”专用错误
      且本实例无引擎代/无 CLI 运行/锁目录不存在时，允许进程内写（保留既有安装前保存）。engine_setup.dart
      只做这一处窄改动（记入口/顺序；不碰 auth/MCP）。
   c) 父侧：锁事务失败要尽快感知 helper 退出（不靠 30s 看门狗）；对 helper 退出码/stderr 分类记录。
4. 绿例与严格负例：
   a) R1/R2 原测试不改判据转绿。
   b) 真实 pi 持锁 9s + helper 依赖故障：期间 settings 全字节不变；startError 非空、status≠running；
      holder 提交后（恢复有效 helper）新 start 成功且两方字段都在。
   c) 真实锁占用超预算：holder 释放前 App 端失败、helper 已结束、文件不变；释放后新事务成功；
      断言 start<failed_at<holder_released 且失败时锁目录仍属 holder。
   d) 保留并更正：坏 JSON/UTF-8/root 非 object、用户 shell/npm、no-op/null、同进程队列、
      真实 powerline↔App、真实 pi↔App 双向、两 App 并发、陈旧锁、写失败。
5. harness 耐久化：orchestrate.py 去掉硬编码 TEMP；显式 --root/--node/--pi-cli/--pi-sm/--runtime-red/
   --runtime-green/--dart/--out 参数（或环境变量），预检失败 exit≠0 直接停；修复失败断言
   （holder 释放时间、单调时钟、失败瞬间锁状态、字节不变）。新目录从耐久输入可复跑，原交付脚本只读。
6. 报告事实更正（审查 R3）：清单数量（成员/含自身）、8 项后像、原 tools/run-logic-tests.ps1 与自制 parallel runner
   分列、冷启动样本来源/测量范围（process 端到端 vs helperMs）、陈旧锁由下一竞争者回收非自动消失；
   Windows/Android 分列，不编造新 PASS。
7. 分别跑：dart analyze 文本零问题；原 tools/run-logic-tests.ps1 完整自然结束并持久化 exit/时长（不与其它
   重资产 worker 并发）；受影响 host/runtime；真实三写者红绿。原自制 parallel 64 文件结果只作历史记录，不作本轮判据。
8. 交付：窄产品/测试补丁（基于 C3 基线、叠加最终 DS1 修正；powerline 以 006a9b6d 后像为固定前置、不覆盖 RPC 块）、
   后像、REPORT/DESIGN-R1/WRITERS/INTERFACE-DS4-DS5-R1/CHANGED_FILES/INPUTS/OPERATIONS/checks/OPEN-ITEMS/SHA256.json；
   前后像完整哈希、清单不自包含、相对路径排序、双读复核。
   判据：复审门——两个独立红例在不改判据下变绿、无新裸写退路、真实 holder 时序成立、重跑入口不依赖旧 TEMP、
   原完整 runner 有实际 exit；Android/最终组合仍由 DS6/DS5 补。

## 停止条件
- 同一环境/同一错误重复两次 ⇒ 停止该依赖步骤，交“精确阻塞+所需能力”；不重启共享 ADB/不杀他人 Gradle。
- 不操作任何手机/平板；不读取真实凭证；不跑付费调用。
