# DS1-R1 设计：共同 settings 锁的失败语义与 helper 生命周期

## 1. 复审事实与设计目标

- FACT（R1）EngineService 旧的 allowIdleFallback 逻辑只用“本实例没有本地写者”推断“外部也没有写者”。
  本地状态无法观测另一个进程（真实 pi / powerline）是否持锁，所以该推断在构造上不成立；实际复现中
  App 在真实 pi 持锁时裸写 shellPath/npmCommand，pi 提交后两键丢失，且 startError=null、状态 running。
- FACT（R2）旧 helper 在 await lockfile.lock 之前创建 readline，锁获取不在 try/finally 内；抢锁失败
  只设置 exitCode=2，不关闭 stdin/readline，进程在 5s 预算失败后仍活着（7.068s 仍在，父端关 stdin 才退）。
  父端 30s 看门狗才暴露失败；原 harness 只查 exit!=0+异常字符串，把“holder 释放 21 秒后才失败”误报为通过。
- 目标：失败必须可证地保持原字节并可见；helper 自己有时限地收尾；测试判据必须读真实锁现场/字节/时间，
  不得用本地 idle 假设或纯异常字符串代替。

## 2. R1：写者失败分类（最终语义）

| 场景 | 旧行为 | R1 行为 |
|---|---|---|
| 已安装资产、helper 依赖缺失（require proper-lockfile 失败） | 本地 idle ⇒ 进程内裸写 | 抛 SettingsLockException；原字节不变；start() 失败；状态非 running |
| 已安装资产、外部持锁超过 helper 5s 预算 | 父端 30s 看门狗后失败；期间可能裸写（启动期） | helper 5s 预算后 exit 2；父端约 5.1-5.5s 收到失败；原字节不变；状态非 running |
| 已安装资产、协议截断/畸形、写入失败 | 部分场景退化为裸写 | 抛错；原字节不变；仅 helper 自己 temp 清理 |
| 安装前（bundle 未安装） | 本地 idle ⇒ 裸写 | 仍允许进程内写，但触发条件改为 EngineSetup.piCli() 抛 EngineAssetsNotInstalledException（正向安装态证明） |
| 本实例引擎代/CLI 仍可能存在 | 由 idle 计算排除 | 即使收到“未安装”类型也拒绝写（拒绝-only guard），避免安装状态与运行态不一致时误写 |
| 坏 JSON / 非 UTF-8 / root 非 object | 拒绝并备份（R0 已改） | 不变；启动期同样拒绝，不再以 {} 覆写 |

安装前保存的可证性（FACT + 推导）：锁能力（proper-lockfile）与 pi/powerline 可执行文件来自同一份
pi 资产；当 EngineSetup.piCli() 判定 bundle 未安装/版本不匹配时，该 support 目录下不存在可运行的
pi-apk bundle，因此外部 pi/powerline 无法以“会写这个 settings 文件”的形态运行。该论据只覆盖
“bundle 未安装”，不覆盖“已安装但依赖损坏”——后者必须报错（R1 的原复现正是后者）。

## 3. R2：helper 生命周期设计

### 3.1 资源与顺序

- 所有资源（readline/input、stdin、锁 release、temp 文件、stdout/stderr 刷新）都在同一 try/finally 内；
  正常提交/放弃/协议失败/require 失败/锁失败/读失败/写失败/父进程提前关 stdin 走同一收尾。
- 收尾顺序：关闭 readline → 销毁 stdin（释放句柄）→ 删除自己的 temp（若存在）→ 只释放“自己已拿到”的
  release()（有预算）→ 刷新 stdout/stderr 后设置 exitCode 自然退出。
- 抢锁失败时 release 为 null：不关闭/不删除任何已存在的锁目录；陈旧锁回收仍由 proper-lockfile 的
  stale 语义在“下一竞争者”处发生。

### 3.2 预算（分开记录）

- LOCK_BUDGET_MS = 5000：显式墙钟 deadline；用 retries:0 单次尝试 + 20ms 退避轮询到 deadline。
  为什么不直接用 retries:250/minTimeout:20：实测 wall time 被定时器/文件系统抖动放大到约 7.8s，
  与“5 秒锁等待预算”不符；显式墙钟使预算可测（本轮实测失败 exit 约 5.1-5.5s）。
- CLEANUP_BUDGET_MS = 1000：release() 与 stdout/stderr 刷新各自用 budget() 竞速；
  保证收尾不会无限挂起。两者分开记录在程序常量与本文档，证据里分别体现（锁预算对应失败耗时，
  收尾预算对应 exit 前的清理上限）。
- 退出码：0 已提交/放弃；2 锁/require/读/写/校验失败；3 协议截断/畸形或坏 UTF-8（与 R0 保持一致）。

### 3.3 父端

- 先关 stdin（让 helper 的“等下一帧”路径得到 EOF）→ 等 helper 退出（5s + 3s SIGKILL 兜底）→
  再取消 stdout 订阅/收 stderr。顺序反了会让 helper 在 finally 刷新 stdout 时收到 EPIPE，
  把已提交事务误报成 exit 1（本轮实测发现并修复）。
- helper 自身已保证 5s 失败退出；父端 30s 看门狗只作为最后兜底，不再承担“发现锁失败”的职责。
- 首帧缺失时错误信息包含：耗时 ms、exit code、stderr 文本（截断到 8KB），便于定位。

## 4. EngineService 结构

- settingsTransaction：唯一跨进程事务入口；override（测试）优先，否则 _cliContext 启动 helper。
- _cliContext 对 EngineAssetsNotInstalledException 原样上抛；其他错误包装为 RpcException（保持原有诊断信息）。
- _preInstallSettingsWrite：仅在收到该类型化异常时调用；内部再检查本实例引擎代/停止中/spawns/orphans/
  cliRunning/restartTimer，任一存在即拒绝（抛 RpcException）。
- startup 两处写者直接复用 settingsTransaction；不再存在 _startupSettingsTransaction。
- 删除 _settingsIdleNoWriter：任何“本地空闲”判断都不再作为写权限依据。

## 5. 测试缝（为什么需要、边界）

- 既有 runtime/host 用例大量使用假资产（文本 cli.js/libnode.so 或纯单例），其中没有可运行的
  proper-lockfile；R0 靠裸写退路“碰巧”通过，R1 删掉退路后这些用例会因启动期配置写失败而变红。
- 处理：EngineService 构造参数 settingsTransactionOverride（Fixture 传 skipSettingsTransaction，
  跳过配置写但保留进程生命周期语义）；static debugSettingsTransactionOverride 供 SettingsManager.instance
  用例传 passthroughSettingsTransaction（仍执行 ConfigStore 队列 + 原子写，保住这些用例原本验证的
  写入安全/拒绝语义）。
- 边界：生产代码永不设置这些 override；跨进程锁合同由使用真实 helper 的 host/contract 用例覆盖；
  settings_override.dart 注释明确写出该边界。

## 6. harness 判据重新设计

- lock-timeout 旧判据：exit==1 + “SettingsLockException”子串 ⇒ 不查失败时 holder 是否仍持锁；
  本轮复现显示 holder 释放约 21s 后 App 才失败，旧判据仍 true。
- 新判据同时要求：holder 进程在失败瞬间仍存活、release flag 尚不存在、.lock 目录仍在、失败耗时 ≤12s、
  失败期间 settings 字节不变、释放后重试成功。结果纳入 checks/harness/harness-results.json。
- 新增 helper-budget 场景：真实 holder 持锁时直接跑产品 helper 程序，父端不关 stdin，要求 4-9s 内自行
  exit 2、stderr 指出锁冲突、文件不变、holder 的锁目录与进程都还在；释放后 App 重试成功。
- stale 场景：断言失败尝试后锁目录仍存在（不是自动消失），10.6s 后的下一竞争者成功回收。
- timing 场景：samples_seconds（Dart 进程端到端）与 helper_ms（helper 端到端）分列记录，避免把两类数
  混称同一次 5 样本。

## 7. 未采用的方案

- 全部禁用安装前保存：会破坏既有首装前配置能力，且不能替代“可证无第二写者”的设计。
- 纯 Dart 抢锁：Dart 的 Directory.create 对已存在目录静默成功、Directory 无 setLastModified，
  无法实现 mkdir 原子锁与陈旧判断（R0 已实测，未改）。
- 失败时删除/抢占他人锁：会破坏 pi/powerline 正在进行的写，明确禁止。
- 忽略错误继续 running：会在用户无感时丢字段，明确禁止。
- 用 fake helper 协议返回代替真实抢锁失败：复审明确要求真实 EngineService + 纯 helper 两层回归；
  本轮 host/contract 与 harness helper-budget 都使用真实 Node + 真实 proper-lockfile。

## 8. 风险与 UNKNOWN

- UNKNOWN：Android 上 helper 冷启动与 5s 预算的实际 wall time（DS6）；若移动端更慢，预算是否需调整
  需设备数据，本轮不擅自改。
- UNKNOWN：EngineSetup._ensurePiHome 首启/迁移写者与其他写者的并发窗口（保持 OPEN，不用 idle 假设关闭）。
- RISK：严格失败改变了“helper 依赖损坏时 start 仍 running”的旧行为；最终 UI 需确认错误可见（OPEN）。
