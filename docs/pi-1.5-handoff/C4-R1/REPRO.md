# 复跑与继续条件

**FACT**：原始输入和输出均保留完整SHA；各分项脚本只在自己的系统TEMP创建隔离假配置，没有用户凭证依赖。重跑会在分项交付目录写新的结果，需先保留本轮冻结证据及SHA，避免把新执行输出与旧清单混用。

1. 核对INPUTS-SHA256.json、checks/INPUT-FROZEN-VERIFICATION.json及checks/LATEST-V2-BINDING.json。前者绑定本轮实际运行旧源，后者记录最新C3的11个消费者/25个资产相同及两项非消费者差异；不要重复叠加W3/W4/C1旧补丁。
2. 源码入口复核：运行consumer-audit/audit.py；回读SOURCE-EXCERPTS.json列出的实际供应商、设置、SettingsManager、扩展多行文本入口，不能由搜索零命中宣称所有版本永无编辑器。
3. schema/生成文档复核：运行schema-audit/audit.py，核对44节点及ref、81顶层字段与生成文档行；固定schema和生成文档只读。
4. 实际外部消费者：按editor-audit/REPORT.md运行replay.py和summarize.py；需现有VS Code安装版本/服务器与固定schema SHA仍一致。核对71空说明、71补全键命中、30值结构候选、9描述对照、json/validate返回[]及退出0。不同版本必须另记新消费者，GUI截图另验。
5. 运行checks/run_checks.py：它解包固定600项到新TEMP，沿已有锁离线解析并恢复锁字节，运行analyze、完整logic及既有三文件23项runtime，归档假配置证据后校验并清理本轮TEMP。实际命令、cwd和退出码以COMMANDS.json为准。
6. powerline修前/后、6项最终宿主检查、web受控/公开样本及配置交错，按main-task/REPRO.md执行；适配只对固定0.22.0的index.ts，严格核对基线/最终SHA。未修的跨进程红例预期退出1，不能算通过。
7. 重新生成C1增量：运行assemble_fields.py、assemble_two_rows.py；应仍为2个原编号、44路径/71实际语言服务位置，C1整表不变。每路径保留实际消费者、原节点/ref、生成文档依据和边界。
8. 候选设备续接仅在安装条件恢复且C3/C2再次明确交接后，按main-task/DEVICE-FIXTURE.md使用独立debug空agent；每点击前dump、前台/截图尺寸安全门、禁系统BACK，写后复读并同轮恢复。不能自动重试本轮用户限制/取消安装，也不能改用正式用户配置。正式覆盖安装与恢复验证归W6-A。
9. 对INTERFACE-C3.md的配置竞态，先取得共同提交/锁协议实现，再让原真实交错红例转绿；仅顺序写入成功或SettingsManager宿主通过不关闭跨进程条件。

**UNKNOWN**：候选设备保存/复读与新适配页面、手机、GUI编辑器像素和跨进程协调仍需上述独立证据；没有相应输入时保持未知，不以生成文档、宿主帧或交接文字替代。
