# DS2 R4 执行计划（PLAN）

**Goal（一句话）**：按 `D:\PiAndroidDispatch\pi-1.5-final-dispatch-20261106-r2\DS2.md` 执行 DS2 R4，把可复跑证据与窄补丁耐久交付到
`F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R4\`；不覆盖封存、不写共享 App、不派 worker、不自批。

本文件是工作记录；最终交付物在 F 盘输出目录。每一步执行前重读本文件 Goal 行与 `LEDGER.tsv` 末 10 行。

## 0. 环境与已核事实（FACT，来源见括号）

- 环境探针 PASS（`D:\PiAndroidDispatch\...\Verify-Environment.py` 经 `Run-DS2.cmd`，本会话实测）：TEMP=TMP=TMPDIR=`D:\PiAndroidTemp\temp`；
  `PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces`；python/node/powershell 子进程均继承；探针文件关闭后不存在。
- 任务根：`D:\PiAndroidTemp\workspaces\DS2-20261106-1247k3m9`（本 worker 唯一 nonce 1247k3m9）。
- 输出目录：`F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS2-after-lead16-R4\`（实测此前不存在 ⇒ 不用后缀）。
- 双仓：root HEAD=`69ec483749f2139a548b6e2de4df968ca04e81b9`，status 2276 行（多为历史 `_scratch/` 未跟踪，只读）；
  pipocket HEAD=`7182ed947b97aba909dd39858d0ac0455b53262f`，status 53 行（历史 `verification/` 未跟踪，只读）。
- FINAL16 zip：427,334,154 B，mtime 2026-11-05T17:37:32Z；期望 SHA256=`7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659`（P0 实算复核）。
- 模型/思考：runtime 报 `deepseek-flash`；思考开关/档位本入口未显示 ⇒ UNKNOWN（不虚构 high）。工具：本地文件/终端已验证；ADB 待 P8 实测。
- 既有候选状态（FACT：FINAL16/REPORT.md、OPEN-ITEMS.json、DS2-ARTIFACT-AUDIT.json）：host 30 成功/2 失败/2 错误；公开 reset Windows errno1314；
  平板业务未验证；**R3 APK 未耐久入清单且 dartKernel 与 baseline 相同 ⇒ 当前 R3 不能接入**，R4 全部重建证据。

## 1. 假设（ASSUMPTION；证伪后的回滚动作写在括号）

- A1 `F:/flutter-sdk` 与 `D:/Android/sdk` 可用（ANALYZE.json/APK-r3.json 已使用过；P2 实测复核）。（证伪 → 记录精确错误，改用已登记 SDK 路径，不猜）
- A2 FINAL16 解包树可独立构建；3 个机器本地 `local.properties` 缺失，须按本机 SDK 重建。（证伪 → 只补 local.properties，记录差异）
- A3 专用模拟器可由本 worker 独占创建/启动（P8 前实测；不重启共享 ADB、不杀全部 Java/Gradle）。（证伪 → 设备结果如实标 UNKNOWN，继续宿主实验）
- A4 所需输入均可从 F 盘只读封存与源码资产取得，不需下载新第三方运行依赖。（证伪 → 记录并停下来问范围）
- A5 只读工具（读文件/hash/列目录）不经 Run-DS2 不影响结论；**所有真实程序**一律经 `Run-DS2.cmd`→`run-op.py` 记录 argv/cwd/env/exit/原始日志。（若 leader 判不符 → 可全量重跑补记录）

## 2. 步骤与验收（每步一小批改动/证据；先红后绿；判据不降）

- **P0 环境/输入基线**：hash+ZIP 完整性+成员安全+解包；记录双仓/模型/占用；建 `OPERATIONS.jsonl`。
  验收：SHA256/字节/成员数匹配；无绝对/越界/链接/重复成员；解包计数=622；local.properties 缺失计数=3；D 盘余量充足。
- **P1（派发1）** 读 REVIEW/DS2-ARTIFACT-AUDIT/DART-CORRECTIONS + R2/R3 原件；把上轮运行/结束/清理原始日志耐久归档 `R4/raw/prior-round/`；
  只清自己可证的模拟器/包/转发。验收：R3 “无引擎/无工具结果”如实保留；元数据错误进 ERRATA 追加、不改旧 raw；旧被拒删不重试。
- **P2（派发2）** FINAL16 干净副本 + leader `DS2-0001/0002` check→apply→后像；不叠原 R3 0001/0002；真实 `dart analyze`。
  验收：check/apply 均 0；两文件后像 SHA=66d941…/ebf94c…；`analyze` No issues found。
- **P3（派发3）** 受管 tools 绝对目录完整安装生命周期（`LensAssets`→`LensRuntime.environment`→`SgRunner`）+ JS 0003 回源最小修正（先回源，不盲改）。
  验收：连续两次 ensure 只安装一次（安装次数/marker/成员字节证据）；受管绝对路径发现正例；不存在/不可执行/项目不受信任等原安全负例；
  lens 工具层实际红→绿（不以 shell 成功代替）。
- **P4（派发4）** 资产 tgz 统一 `package/` 顶层真实解包合同；`EngineAssetTransaction`/`LensAssets` 冷装、修复、reset/再装、canary 保留。
  验收：真实安装入口接受同一 tgz；成员路径/权限/链接/manifest 版本/哈希证据；不能 vm 直接解包冒充。
- **P5（派发5）** 按 R2 实际归档名映射 13 项 grammar NOTICE 文本（TSX/TypeScript 可共用来源但逐路径说明）；补 12 条 MISSING；核 18 分发路径 + bash/yaml override。
  验收：逐 wasm→上游版本/提交→许可文本→最终 notice 成员；同一最终 tgz 内容齐全；不以 17/18 lock 或一份 cue 称 13 份完成。
- **P6（派发6）** 堆策略只限 `EngineService` 创建的引擎子进程；回源 RPC 与 CLI 两条通道；显式 `engine_args` env 优先；真实内存测量。
  验收：两通道实际 env/argv；显式配置优先级；默认冷启/六包/峰值/资源不足准确终态；25%/512–1536 只是待证候选，不自动获批。
- **P7（派发7）** 用修正后真实源码前台 Flutter 构建独立 debug APK（不在旧 APK 上只换 tgz）。
  验收：analyze 0；原 logic 全套；受影响 runtime/安装用例；build exit0 且 `Built build`；APK 内 kernel/tgz/manifest/native 与源码后像对应；APK+精确源码/资产归档耐久入清单。
- **P8（派发8）** 只用自有专用模拟器：精确包/截图/新 dump 导航引擎页，真实点击/回读，取引擎进程与日志；失败分层（安装/导航/引擎），不点猜测复位。
  验收：业务发送前确认实际 RPC 主入口/包范围；不把仅 58 字节事件文件当工具证据。
- **P9（派发9）** 真实合法项目：`WorkspaceManager`→`cwdOverride`→`enterWorkspace`；核 nonce/cwd/会话；原未预激活夹具运行中激活，受控诊断关联请求/响应/agent 事件。
  验收：实际 loop 恢复、settled/restored/fixture_final、异常/中止 finally 恢复样本且 hash 相同；不得用 `session_start` 预激活关旧缺口。
- **P10（派发10）** 在该实际 pi 主入口完成全部 13 工具矩阵（AST search、outline 非空、replace 预览不写/真实 apply 与恢复、symbol_search 索引与 project_report graph、
  LSP 确认/TS2322/defer/suppress；definition 与 documentSymbol fallback 分列；6133 保持 blocking）。
  验收：每行 schema/请求/响应/isError/来源/写前后 hash/终态；原 wrong/no_server/五个只错误红例保留，不降 expected。
- **P11（派发11）** 交付装配：App/扩展源码/生成资产/NOTICE 分开窄补丁、最终字节、真实工具矩阵、资源原始数据、完整可复跑入口、REPORT/INPUTS/CHANGED_FILES/
  OPERATIONS.jsonl/checks/OPEN-ITEMS.json/SHA256.json；耐久归档后清 TEMP；复盘教训给 leader（不改长期记忆/AGENTS）。
  验收：哈希完整 64 位、交付后双读、清单不自包含、无 TEMP-only 链接；封存未改；DS5/DS6 边界遵守。

## 3. 自审（fresh pass：只重读 Goal+Plan；派发禁止派 worker，故本会话自审并记录）

- Q1 缺步骤？→ 补了 P0（hash/安全/解包/磁盘/仓库/模型/占用）与 P11（清 TEMP/复盘）；实体手机/平板不做（派发禁用），设备层只自有模拟器。
- Q2 未验证假设？→ A1/A3/A4 在 P0/P2/P8 尽早实测；`local.properties` 缺失在解包后立即核（A2）。
- Q3 更简路径？→ 否。判据来自原断言，R3 证据不可复用（kernel 与 baseline 相同）；不能以一次采集替代完整生命周期。
- 修订：P3 与 P4 都改 `lens_assets.dart`/资产树，串行执行、先 P3 后 P4；P2 后先建立 analyze 基线再进 P3；logic 全套（实跑 ~1098s）放在产品改动收敛后的
  P7 前整跑一次，并保留原始 JSONL；中间每批产品补丁后至少 analyze+受影响用例。
- 风险：①完整 logic ~18 分钟、构建 ~6 分钟 → 用长 timeout 前台跑并落原始日志；②解包+构建+APK 占 D 盘 → P0 先测余量；
  ③审批已设为 never（用户改）→ 若删除/写入被策略拒绝，记录原错误并停止该操作，不改壳/不重试绕过；④设备纪律：只自有模拟器，禁实体设备、禁重启共享 ADB。

## 4. 执行记录

- 决策/漂移记录：`LEDGER.tsv`（ts/phase/decision/why/evidence/result）。
- 命令记录：`OPERATIONS.jsonl`（完整 argv/cwd/env/时间/退出码/原始日志路径）；原始 stdout/stderr 在 `logs/`。
- 事实追加：`FINDINGS.md`（append-only）。
