# W4 leader复核与派发依据（2026-11-05）

**FACT**：最新分工为“leader收口审查及轻度修复，复杂问题交其他会话”。完整派发见[入口](../W4-fix-dispatch-2026-11-05.md)。此前“lead直接做完全部”的安排被本次用户指令替代。

## 1. 已完成的局部修复

| 修复 | 证据和范围 |
|---|---|
| 非顶层弹窗过期时按自身路由移除；cancelAll清两层 | FACT：host-before两项失败；host-after两项通过；runtime-current复跑包含同两项真实Flutter宿主测试 |
| RPC与CLI子进程TMPDIR指向App私有cache | FACT：engine_temp_test通过真实宿主Node写读；Android App启动的Node也观察到写读成功，原始输出未独立归档，见ANDROID-OBSERVATIONS.md |
| subagents权威终态优先，不再把complete/stopped等落回日志猜测 | FACT：真实0.84后台完成和按ID停止样本已归档；async-before失败、async-current退出0。paused/partial/rejected依据源码契约，尚无各状态动态样本 |
| 修正材料边界与哈希 | FACT：协议报告清单过期哈希已修正，保留before及更新记录；“外部进程写入配置”改成写入进程未确定 |

**FACT**：新增cold-start修复只是候选：命令表等待10→60秒，并在命令表返回、模型仍为省略号时刷新。已静态检查、构建和模拟器安装，但未完成新版本Android回归；交C3判断并完成。不要把此项写成已验证修复。

## 2. 复核结果与补丁顺序

**FACT**：analyze-current.json退出0；runtime-current.json退出0（三项）；async-current.json退出0。历史analyze/logic.json是较早dialog补丁时点62/62。新补丁完整logic补跑一次外层180秒超时、另一次仅保留到asset_bundle_test的日志且无退出记录，故当前整套结果UNKNOWN，C3须定位并收齐。

应用顺序：共享HEAD 7182ed947b97aba909dd39858d0ac0455b53262f（先复查漂移）→W3文本及候选资产→W4原v2→stable-fixes.patch。startup-candidate.patch仅由C3在此基础上接手。lead-fixes.patch是两者合并版，仅供审阅/等价重建，不能重复叠加。旧dialog-route.patch已被包含，不再单独应用。

**FACT**：patch-check.json证明两补丁在按原文件构造的隔离基线上check/apply均0，最终9文件与files/快照相同。该检查不是整App运行验收。files/包含startup候选，不可直接覆盖稳定基线。所有哈希见SHA256.json。

## 3. 尚须解决的复杂工作

| 任务 | 关闭条件 |
|---|---|
| C1 协议/压缩 | W0-F未覆盖子项经真实引擎路径补证，实际请求次数、abort/500KiB、MCP/SDK等逐项结论 |
| C2 lens | 13工具逐项实际Android能力、必要可移植适配与依赖闭包；注册不算完成 |
| C3 subagents/慢启动 | Android前后台、按ID停止、父进程重启恢复、内存、慢加载及完整检查通过 |
| C4 powerline/web/config | 可见核心操作、来源明确的数据、真实配置写入协调；受控与公开联网证据明确分开 |
| C5 独立总审 | 收齐补丁后独立集成、检查和W6-A准入结论 |
| W6-A正式交付 | 同签名版本/资产策略、私密备份与恢复验证、手机后平板实际验收和交付物复核 |

**INFERENCE**：现阶段可以隔离集成已有修复，尚不足以批准正式升级验收；若上述缺口被新实测关闭，应据新证据更新结论。W5文档预览及明确发送模型仍为第二期，不被本次派发取消。

## 4. 设备、隐私与清理

**FACT**：physical-baseline.json保存双设备只读核验；手机1.4.3/252、平板1.4.4/253。用户最新明确允许主动切换所需应用，切换后包名/截图/点按前读取规则仍适用。最终是否在线须重查。

**UNKNOWN**：历史models.json/mcp.json写入者无法由mtime判定；不要为追求关闭该项而回滚用户配置。完整服务端/计费请求未测，缺授权或真实材料时如实分列。

**FACT**：主App共享跟踪文件未改，本轮仅在pipocket/verification/w4-lead-2026-11-05保存debug候选；没有正式包覆盖安装。复跑脚本与数据来自隔离环境，未读取用户auth.json；测试provider仅假凭证、本地faux。

**INFERENCE（复盘）**：本轮缺少原始输出即时归档、完整套件超时后退出记录不完整的问题，应由接手者使用持续落盘日志和明确退出记录纠正；现有AGENTS的证据纪律已涵盖，无需新增永久规则。补丁生成遗漏无末尾换行标记曾导致check失败，现已修正并实际check/apply通过。
