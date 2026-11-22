# DS1 PLAN — 共同 settings 写入丢更新修复（pi 1.5 收尾）

目标：App、pi 1.5.0 自身、powerline 在同一 settings.json 上交错写入不丢彼此字段、坏 JSON 不被覆盖；
给出可应用窄产品补丁 + 独立测试补丁 + 真实跨进程红绿证据。不批准最终合并，交 leader 审核。

工作根：C:\Users\12648\AppData\Local\Temp\pi15-ds1-20261105-150822
交付目录：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1/
基线源码：C3-R4/final-v2/candidate-source.zip (sha256 9cba3213…) → ./candidate/
真实引擎资产：W3/candidate/app/assets/engine/pi.tgz (sha256 65fb4a06…, assetVersion 13 / pi 1.5.0) → ./pi-asset/
powerline 固定 RPC 后像：C4-R1/main-task/powerline-index.ts (sha256 006a9b6d…)

## 步骤（每步一个判据）
1. WRITERS.json：列全 settings.json 的真实 writer（App/pi/powerline/其他）、锁对象、锁路径、写入范围、启动前入口。
   判据：每条 writer 有 file:line 与所在进程证据；不存在把“只改 App/powerline”当覆盖引擎的结论。
2. 复跑现有红例（C4-review race-result 同条件）：App 读→真实 powerline 写→App 提交 ⇒ placement above 被覆回 below。
   判据：同合法时序真实失败（非手写 expected），保留 before/extensionAfter/after 原始字节。
3. 锁协议设计与验证：读 proper-lockfile 4.1.2 原实现（pi 资产内），定锁路径/`realpath:false`/陈旧=10s/重试/读改写顺序。
   判据：Dart 侧最小 SPIKE 与真实 proper-lockfile 双向互斥（谁持锁另一侧 ELOCKED；释放后可获；陈旧锁可回收）通过。
4. DESIGN.md：精确协议、失败行为、持锁边界、放弃 Node helper 的理由（若无 helper）。
   判据：DESIGN 中每条失败行为有对应用例编号（步骤8）。
5. 最小改 App 写入口：SettingsManager._updateSettings + EngineService._ensureShellPath/_injectNpmCommand；
   坏 JSON/非 object 根拒绝且保留原字节；其余键保留；不再 catch→{} 覆写。
   判据：新增主机测试红→绿；原行为（合法配置/自定义 shell/npm）保持。
6. powerline 共同 writer：在 C4-R1 后像上只改 writePowerlineSetting，锁→重读→改→原子写；失败不裸写。
   判据：输出 index 完整哈希记录；锁定时长/失败行为有测试；启动前(no engine) App 仍可保存。
7. 受控并发重放：App↔真实 powerline、App↔真实 pi FileSettingsStorage、两个 App 写入；两侧先后互换。
   判据：所有独立字段合并保留、日志串行；不是只判进程 exit0。
8. 失败用例：锁超时、写入失败、坏 UTF-8/坏 JSON、根非 object、项目有/无 powerline、自定义值、
   安装前保存、引擎启动中保存；失败不留部分写入/不永久占锁/后续可恢复。
   判据：每例有命令+原始输出+断言结果。
9. 窄补丁（保留原行尾）+ 测试补丁：对原字节 check/apply、后像逐文件哈希；
   dart analyze 文本 “No issues found”、完整 tools/run-logic-tests.ps1、相关 runtime 测试。
   判据：命令+计数+时长记录；未完成项显式列出。
10. INTERFACE-DS4-DS5.json + REPORT.md/CHANGED_FILES.json/INPUTS.json/OPERATIONS.jsonl/checks/OPEN-ITEMS.json/SHA256.json。
    判据：清单按相对路径排序、哈希 64 位、交付后双读复核一致；明确无产品补丁/有产品补丁。

## 停止条件 / 回退
- 互斥 SPIKE 不通过 ⇒ 改走 Node helper 方案（步骤4 评审草稿）。
- 同一失败两次 ⇒ 停下换方案（ds-unstick）。
- 不操作任何手机/平板；设备结论一律 UNKNOWN 归 DS6。


## 执行记录（2026-11-05）

- [x] 1. WRITERS.json：7 个 settings 写者 + 1 个锁原语，逐条 file:line；未把 App/powerline 修补称覆盖引擎。
- [x] 2. 红例复跑：基线 App + 真实 pi 1.5.0 + 真实固定 powerline → extensionUpdateLost=true（checks/s2-red-result.json）。
- [x] 3. 锁协议：proper-lockfile 4.1.2 原实现核对（锁路径/realpath=false/stale=10s/重试）；纯 Dart 方案经实测不可行（Directory.create 静默、无 setLastModified）→ EngineService 管理的 Node 辅助进程。
- [x] 4. DESIGN.md：协议、失败矩阵、持锁窗口/预算、放弃纯 Dart 的实测依据。
- [x] 5. App 写入口最小改：SettingsManager._updateSettings + _ensureShellPath + _injectNpmCommand；坏 JSON 拒绝、保留用户键与自定义 shell/npm。
- [x] 6. powerline 共同 writer：锁→重读→原子写；缺协作环境移动端拒绝裸写、桌面保持；输出 index sha256 ffb03250…。
- [x] 7. 受控并发：三写者同锁、App↔真实 pi 双向、两 App、App 读在锁内 —— 均通过（checks/harness-results.json）。
- [x] 8. 失败用例：锁超时/陈旧锁回收/helper 5 类协议失败/写失败/坏 JSON/坏 UTF-8/根非 object/项目有或无 powerline/自定义值/安装前保存/引擎启动中保存 —— 均通过。
- [x] 9. 补丁：产品/测试分开；对原字节 git apply --check/apply 后像逐文件哈希一致；analyze No issues found；完整逻辑与相关 runtime 计数见 REPORT。
- [x] 10. INTERFACE-DS4-DS5.json + 交付清单（REPORT/CHANGED_FILES/INPUTS/OPERATIONS/checks/OPEN-ITEMS/SHA256）。

## 最终检查结果（2026-11-05T16:2x+08:00）

- dart analyze：No issues found!
- 完整逻辑（同一 64 文件集合）：64/64 通过（parallel 4-worker；wall 498.1s）
- host：9/9（settings_lock 7 + settings_manager 2）；runtime：54/54
- harness：14/14；补丁对原字节 check/apply 后像逐字节一致
