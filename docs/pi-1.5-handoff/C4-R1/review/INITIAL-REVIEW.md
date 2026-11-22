# 独立交叉复核（主任务原始输出待归档）

**FACT**：已逐项对照根 FIELD-44、schema-audit 原 44、固定官方 schema、editor-audit 最终结果及最终 raw-protocol；12 项小范围数据绑定检查均成立。原 44 指针/编号无增删，节点等于固定 schema，71 实例路径及实际返回逐条相同，分类为元字段1/容器21/ref4/标量或联合18，文档为独立行12/父行30/介绍2。脚本与输入 SHA、结果见 `VERIFY.json`。未重跑产品套件或操作设备。

**FACT**：最终语言服务 raw 中有80次 hover（9对照+71目标）、142次 completion（71键+71值）、1次 json/validate；每项请求都有无 error 的响应。根表没有把语言服务结果说成 GUI 截图，也明确 App 候选配置页保存复读未测。此前失败 attempt 不作为最终结果依据。来源：`VERIFY.json:protocolMethods/checks`、根 FIELD-44.md。

**FACT（应修正文档口径）**：根 FIELD-44.summary 从静态 schema 审计继承 `actualExternalEditorExecutions:0`、`deviceActions:0`、`productMutations:0`，没有保存该组数字的 schema-only scope。本轮已执行真实语言服务，主任务另有设备/补丁工作；建议在 assemble 时给这些数字明确子审计范围，或替换为无歧义的 GUI/语言服务计数，避免整轮报告引用错范围。来源：`assemble_fields.py` 的 summary 拷贝和根 FIELD-44.json.summary。

**FACT（应修正文档口径）**：根第38–44行继承的 generatedReference.notes 仍说 `JSON editor hover fallback itself remains unobserved`，与同行已加入的真实语言服务结果冲突。建议只改根组装层为“静态阶段未测；本轮语言服务结果见 externalSchemaAwareEditor；GUI仍未测”，保留 schema-audit 历史原件。来源：根 FIELD-44.json 第38–44行 notes。

**FACT**：根合并结果的 schema SHA 与实际语言服务执行及固定文件一致；当前44/71实值无计数错误。`binding` 变量在 assemble 中被读取但未用于断言；此处当前数据已由本独立脚本完成对照，不把缺断言本身当成本轮消费者缺陷。

**UNKNOWN（补丁待原始证据）**：检查时 main-task 仅归档了变换脚本、RPC/设置竞态重放脚本及 ConfigStore/settings_merge 源，没有补丁前后包源码和 red/green 原始输出。因此不能从脚本预期反推运行成功。需要该代理归档 before/after package hash、真实 RPC 帧、命令退出码及队列/草稿/清理复读后继续核准。

**INFERENCE（补丁候选）**：`apply-powerline.py` 把 RPC publish 分支置于既有 `if (!editorPerf.options.widgets) return` 前，`publishRpcQueue` 自身也没有检查 widgets 偏好。如果该偏好契约为禁用所有 powerline widgets，则 RPC 仍发布 queue preview；如果它只约束终端工厂，此疑虑不成立。需要原包选项说明/调用与 widgets=false 的实际 RPC 结果，暂不作为已证实缺陷。已通知主执行者，不改产品。

**FACT**：本独立检查未发现根合并表引入真实凭证值；语言服务样本是 probe-c4、127.0.0.1 假配置，归档是本任务生成的 models/completion 样本，不是用户配置。依据：最终语言服务 models.json、fixtures 文件清单及已审读源码；未读取用户 auth 文件。
