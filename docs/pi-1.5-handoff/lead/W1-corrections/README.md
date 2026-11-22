# W1 直接补正与运行材料

**FACT**：lead 已直接更正 R2–R4、引用计数口径和网络证明边界，原报告字节保留为 W1-EXTENSIONS.before.md；主报告及原备份同步。没有要求 W1 再修同样内容。

**FACT**：reproduction/ 保存从原系统临时目录读取的历史脚本、完整日志与 sample.ts，SHA256.json 固定每个文件的字节。入库前检查 token/Bearer/JSON 凭证字段；faux 中 w1-dummy 是测试占位。原始日志仍含本地路径；不是可对外直接公开的诊断包。

**FACT**：logs/t1-load.json 对应 runtime-a-load.json；t1-probe 对应 runtime-a-probe；t2-commands/t3-todo/t4-ask/t6-lens/t5-tools 依次对应 runtime-b/c/d/e/f。原始记录 transcript 数组保留时间、方向、完整 obj，含 type/id/isError；摘要是另行加工的阅读版，禁止直接作为协议帧。可按方向抽取 obj 序列供 W4 设计夹具，时间和 id 关系须保留。

复跑步骤（交 W4 实际协议验证时执行）：
1. 建立自己的系统临时根，复制 reproduction 顶层脚本及 cwd/sample.ts。依据 W1 ENVIRONMENT.json 固定六包版本与完整 npm 依赖；agent/npm 从已核验 npm 树复制，禁止复制 auth/models/sessions。agent/settings.json 仅含六包 packages。
2. W1_ROOT 指向该临时根；W1_NODE 指向实际 Node 可执行文件；W1_CLI 指向固定 pi 1.5.0 dist/bundle/cli.js。记录工具链/输入哈希。环境只传必要系统变量和测试变量，排除真实模型凭证；不能以 --offline 代替全进程网络隔离。
3. 执行 Node t1-load.mjs，再 Node t4-ask.mjs；前者注册、后者本地 faux select 往返。rpc-lib 的 finish 会终止进程，退出码须如实记录。t4 的历史 summary 使用字符串截断后 JSON.parse，可能失败；W4 使用完整 logs/t4-ask.json 作证据，必要时移除有损摘要生成并记录脚本差异，不掩盖退出错误。
4. 独立断言 get_commands 的命令集合、select type/id、相同 id 的应答、工具结果 isError=false 及答案内容。不能以脚本 exit=0 单独证明行为。完成后归档新日志并清理自己创建的临时目录。

**UNKNOWN**：lead 未独立重跑；上述归档证明材料存在，不等于重跑通过。新 Android 资产、两设备、真实联网及0.84委派均待 W3/W4/W6-A。原 W1 临时目录属于其他 worker，本轮只读归档，未删除其运行现场；后续由拥有者确认无在用进程后清理。
