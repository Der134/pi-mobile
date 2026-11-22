# W3 候选资产独立复核

日期：2026-11-04。交接对象：W4、W6-A。

**INFERENCE**：W3 可按候选资产验收，W4 可以进入目标资产上的协议与六包适配；依据为下列独立归档核验及桌面重跑。Android 执行、六包完整功能和签名恢复仍可能暴露缺口，不能据此认定一期发布完成。

**FACT**：本轮直接修正 W3/run.py 的 inspect 路径 smoke2→smoke4，避免按交付顺序复跑时引用已失败轮次的目录；为版本、analyze、logic、模块入口及补丁检查加非零退出断言。Python语法检查通过，原脚本/报告保存在 W3-review-evidence；原始历史日志保留，SHA256.json 已更新。完整 npm 安装/打包流水线未因该修正重跑。

## 独立核验

| FACT：检查 | 结果与范围 |
|---|---|
| 交接文件 | 原128项SHA256全部匹配；修正后128项重新匹配，7项候选/恢复资产哈希保持不变 |
| 归档 | pi.tgz逐文件读取，6,418项路径、大小、SHA256匹配；无符号/硬链接或越界路径 |
| 依赖 | 123条lock记录与npm-integrity记录逐条对应；归档121包版本匹配，仅省略两个@types包。本轮未重新下载123份官方tarball，不冒称重复验证其下载完整性 |
| 补丁 | 共享pipocket上git apply --check退出0；未应用到共享库 |
| 模块入口 | 候选解包后独立运行entries.mjs，退出0；12个入口导入、QuickJS三项WASM魔数检查成立。不是Android动态功能验收 |
| 基础协议 | 独立运行1.5.0版本查询、get_state/get_commands，正常stdin EOF退出0，无强杀 |
| 旧会话 | 仅调整副本cwd后switch_session/状态/消息/统计成功，身份保留；另外独立比对当前分支两条消息内容与原f3a/f3c匹配；不证明Android原路径迁移 |
| 资产事务 | 独立使用实际旧/新归档运行migration.dart退出0：12/1.3.0→注入失败仍保留旧包→13/1.5.0→14/1.3.0，真实探针会话/设置副本字节保留 |
| 共享仓库 | 本轮pipocket状态清单前后相同；本轮创建的系统临时目录已删除 |

**FACT**：独立命令、退出码、stdout/stderr与统计见 [verification.json](W3-review-evidence/verification.json)及同目录证据。迁移日志的 `Bad state: W3 injected second swap failure` 是测试预定故障，随后验证旧资产仍active；不能只凭出现错误文本判整体失败，也不能仅凭退出0忽略后续断言。

## 回源核对而未重复运行的部分

**FACT**：W3 evidence/commands.jsonl、dart-analyze.stdout、logic-tests.stdout 对应退出0、No issues found、58/58文件；本轮未重跑整套analyze/logic，没有改App逻辑或候选文件。

**FACT**：目标扩展probe记录pi-ai/pi-coding-agent为1.5.0、34工具、56命令。原始命令帧分组为44 extension、6 prompt、6 skill；W1桌面总167含117 skill，差异不能直接判为扩展丢失。W4仍需按六包工具和命令集合逐项验证，独立运行及实际功能尚未补齐。

## W4/W6 输入与剩余条件

- W4先在自己的隔离App副本核对基线并应用W3-text.patch、复制候选pi.tgz，复读manifest与哈希，再开始目标协议验证。当前共享资产仍为1.3.0，不能测试错对象。
- W4读取已修订W1及lead归档原始材料；lens Android依赖、powerline可见主功能/配置协调、subagents 0.84前后台委派继续逐项完成。
- W6-A核对同一候选资产与W4补丁后集成，重跑项目要求检查。签名恢复APK需同签名、更高versionCode，以及与实际安装候选相比更高的assetVersion；14只是本次事务探针值，不能固定套用到后续更高资产版本。
- W3/recovery仅是旧资产和默认配置备份，不能代替真实用户会话、配置、凭证备份或设备恢复试验。手机和平板各自留证后才能判设备通过。

**UNKNOWN**：内嵌ARM64 Node实际运行、Android WASM/原生路径、六包主功能、真实服务、设备会话原路径及签名恢复APK；分别缺W4动态日志和W6-A手机/平板覆盖安装及恢复证据。

**FACT**：修订报告SHA256 `0a57a2497f62d4ada9f65e8cced7d8c70ec9a86aa273bd761729fd33e95bedee`；候选pi.tgz保持 `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。派发版已绑定，W3无需重派。未操作设备、未发prompt或调用计费模型。

**INFERENCE（复盘）**：本次复跑路径和退出码问题由现有“亲手运行、保留错误、无证据不得通过”规则覆盖，直接修正即可，未新增永久规则。
