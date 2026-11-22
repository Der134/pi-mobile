# Readiness request-driven r4 独立审查

**FACT**：补丁 SHA256 `9f469a64ead03e37340fd535eda08ab08b3e7c83aff699ef1d0aabf2063ee10e`；`SOURCE-BEFORE.json` 和 `SOURCE-AFTER.json` 解析后 103 项一致，analyze/runtime 日志哈希均与 `READINESS-TESTS.json` 一致。作者记录 50 项宿主测试；Flutter 外部依赖未全部封存，设备与完整组合未验证。

**FACT**：源代码调整了请求开始 epoch、发起探测登记、业务请求超时后的 get_state 检查，以及页面恢复共享检查；相关反例与宿主日志由作者归档。空闲 ready 文案仍是最近一次成功的历史结果，无法给出此刻的连接保证。

**INFERENCE｜待实测阻塞候选**：检查 A 在途、notifier 为 checking；较新的公开 get_state B 递增 epoch，但 B 若获得 `success:false` 或成功帧 command 不匹配，代码直接返回而没有更新 readiness。随后 A 的成功会因 epoch 失效被忽略，完成回调只对 unresponsive 状态安排重试，故可能永久停留 checking。须真实服务/受控帧红绿复核后判定，不把源码推导当已复现。

**INFERENCE｜低概率重入**：`_requestReadinessProbe` 在向监听器同步通知 checking 后才登记 in-flight future；监听器若同步切换后台再切回前台，内外两层可能各自发送检查。应补有区分力的计数测试；普通实际操作是否触发尚未知。

**UNKNOWN**：前后台恢复与旧代迟到帧在最终组合、Android/实体设备、长期空闲以及故障重试期间的表现和功耗；需要冻结源码和资产的设备验证。最终结论待上述真实回放与组合复核。
