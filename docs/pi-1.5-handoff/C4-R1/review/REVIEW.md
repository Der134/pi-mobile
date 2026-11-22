# 独立交叉复核最终稿

**FACT**：已逐项对照根 FIELD-44、schema-audit 原 44、固定官方 schema/生成文档、editor-audit 最终原始协议，以及冻结主任务包/补丁/真实 RPC 帧；27 项小范围数据绑定检查均成立，当前复核未列新的产品代码问题。原 44 指针/编号无增删，节点/ref目标等于固定 schema，71 实例路径及实际返回逐条相同，分类为元字段1/容器21/ref4/标量或联合18，文档为独立行12/父行30/介绍2，81项顶层声明确有原文档行。脚本与输入 SHA、结果见 `VERIFY.json`。未重跑产品套件或操作设备。

**FACT**：最终语言服务 raw 中有80次 hover（9对照+71目标）、142次 completion（71键+71值）、1次 json/validate；每项请求都有无 error 的响应。根表没有把语言服务结果说成 GUI 截图，也明确 App 候选配置页保存复读未测。此前失败 attempt 不作为最终结果依据。来源：`VERIFY.json:protocolMethods/checks`、根 FIELD-44.md。

**FACT（已解决）**：首次复核指出的静态零计数范围已在根输出归入 `schemaSourceAuditOnly`，不再作为整轮语言服务/设备/修改次数。第38–44行旧“hover fallback remains unobserved”也已在根组装层替换，保留了 GUI 未测边界；当前复扫旧句0处。原始 schema-audit 没有被暗改。来源：根 FIELD-44.json、`VERIFY.json`。

**FACT**：修前源码 `powerline-index.before.ts` 为136105字节，SHA256 `17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd`。独立审查在专属系统TEMP复制该原文件，亲自执行 patch 的 check/apply，得到逐字节相同的最终源码 `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`，随后已清理该TEMP。ZIP内 index 与独立源码一致，ZIP哈希匹配 `package-binding.json`。来源：`PATCH-VERIFY.json`、`VERIFY.json`。

**FACT**：根合并结果的 schema SHA 与实际语言服务执行及固定文件一致；当前44/71实值无计数错误。`binding` 变量在 assemble 中被读取但未用于断言；此处当前数据已由本独立脚本完成对照，不把缺断言本身当成本轮消费者缺陷。

**FACT**：已再次直接读取旧/最新C3源码归档，最新源码SHA为 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`，与 `checks/LATEST-V2-BINDING.json` 一致；11个配置消费者及25个引擎资产逐字节相同。此为源码/资产映射，不是本复核运行最新V2套件或设备的证据。来源：`LATEST-VERIFY.json`。

**FACT**：真实 RPC 修前 dialogs/editor均为空、队列仍queued；最终修后5个选择帧、两次set_editor_text及队列sent均有原始输出。此前独立复核指出的“关闭powerline后再开queue会复活widget”已保留真实红例 leaked=1，并在最终guard加 `!enabled` 后同入口为0。widgets偏好guard也保留。来源：`main-task/raw/powerline/{before,after,disabled-before,disabled-after}-result.json`及同名raw。

**FACT**：冻结的6项主任务检查均exit0且绑定同一最终源码哈希。第6项采用 `raw/powerline/final-settings/command.json` 的04:33:10→04:33:44同次命令，根 `final-checks.json` 第6项与它完全相同。损坏样本的brokenWritten/extensionRejected/appRejected三次字节SHA均为 `0ac93d09498cc2c6c88d6ed8685c1966208660d693b761cbfee356a27c5e3e48`，App委托的坏文件分支退出255。历史第一次设置检查exit1保留在final-checks-first，本复核没有把它当最终失败，也没有拿旧成功摘要代替冻结新命令。

**UNKNOWN（保留产品边界）**：真实文件跨进程竞态红例仍显示powerline写入above后被旧App委托快照覆盖为below；本轮6项绿色检查不等于该竞态已修。关闭仍缺共同协调写者实现及同红例修后证据。设置重放直接调用ConfigStore+mergeSettingsPatch，不是SettingsManager实例或设备页面；主任务报告已明确该范围。手机/候选页写回、Android扩展可见行为与GUI编辑器截图仍需相应实际入口证据，正式旧包表单截图不代替候选验收。

**FACT（历史复核过程）**：首次静态复核与当时输入哈希保存在 `INITIAL-REVIEW.md`、`INITIAL-VERIFY.json`；其中的“待归档”和两处口径问题属于当时中间状态，已由以上冻结结果及修正取代。第6项初次退出码异常的根因需要旧测试入口源码或对照才能独立判定；本最终稿只确认原始失败现象及最终修后字节/退出码，不以推测归因阻挡当前有效结果。

**FACT（清理边界）**：主执行者本轮收尾消息报告，其主任务自有TEMP已归档，但Remove-Item被自动审批检查以blocked by policy拒绝。本独立复核没有执行该删除，也没有建议更换工具或让主执行者代删；残留由主任务按拒绝事实登记。本复核自己创建的patch验证TEMP已按 `PATCH-VERIFY.json` 清理，两者不混算。

**FACT**：本独立检查未发现根合并表引入真实凭证值；语言服务样本是 probe-c4、127.0.0.1 假配置，归档是本任务生成的 models/completion 样本，不是用户配置。依据：最终语言服务 models.json、fixtures 文件清单及已审读源码；未读取用户 auth 文件。
