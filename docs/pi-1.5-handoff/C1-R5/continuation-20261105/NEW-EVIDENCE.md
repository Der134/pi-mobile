# 新收到证据的按行登记

**FACT**：本接续只新增下列证据登记与范围判断材料；原R5交付、ZIP和134行表未改，状态保持121／11／2。未建立R6或发布新的总体验收结论。来源：NEW-EVIDENCE.json、REMAINING-13.json；原R5只读校验仍为333清单/331 ZIP成员匹配。

| 原编号 | FACT：本次收回并回源的新增材料 | UNKNOWN：尚缺关闭材料 | 状态 |
|---|---|---|---|
| coding-agent-002 | C3-R4实际手机主包取消后图文；源码SHA仍d0080c44…7159e，主包与安装后记录同为eec9bcfb…0a771 | 大参数/代码密集流式负载、实际缓存消费和有条件的时间/资源及最终设备范围；单次取消截图不代替 | FACT_PARTIAL |
| coding-agent-039 | 同一主包的A/B/C语义条目分别有partial-A/B/C-3；已目视B卡文字、图片与15.5s失败标记，图片部分裁切 | 最终Flutter代码/工具行的缓存、Markdown/高亮与完整像素/负载条件；不宣称三张完整图片均已目视 | FACT_PARTIAL |
| ai-014 | 对应实际流式用例已有手机可见结果和原始UI文件，输入/包/设备尺寸有绑定 | 最终解析/归并/渲染分段与资源观察、工作量及区间；不据样本声称全局复杂度 | FACT_PARTIAL |
| coding-agent-030 | simple轮failure明确在导航到引擎页前退出；matrix轮另在找不到“重命名会话”处退出，原失败保留 | 实际停止、signal/writer close、PID/PPID/PGID、后代退出及重启/旧代隔离；导航退出不能算引擎停止成功或失败 | FACT_PARTIAL |
| coding-agent-098 | C4新consumer-audit绑定同一较新C3源码；schema-audit全44原指针保留，生成文档映射已列 | 对应最终产品/外部编辑器的实际消费结果、版本/资产/APK、字段/提示或写回复读；生成映射不代替 | FACT_PARTIAL |
| coding-agent-115 | C4读源区分供应商固定表单、普通扩展EditorRequest和schema-aware编辑器；4个ref及目标/父子说明回源 | 外部编辑器实际hover/completion和现有App入口真实表现；未收到完成报告，不把“正在测”算通过 | FACT_PARTIAL |

**FACT**：C3源/主APK现有文件哈希与R5较新绑定一致；手机安装后`installed-apk.json`同哈希。原simple截图包名前台为`com.pipocket.pipoc.debug`、1440×3168，语义条目包含各自label及partial；本轮只读既有材料，未操作设备。原25资产边界复用R5绑定：两代C3逐字节相同，相对C1的2个JSON仍保留CRLF差异。源码/APK/原始UI与清理文件的完整SHA在NEW-EVIDENCE.json。

**FACT**：C4已取得部分静态交付，consumer-audit清单4项、schema-audit清单18项逐项大小/SHA复核；44指针与原清单一致、sourceArchiveSha256与较新C3绑定一致，TWO-ROWS仍保留两条原owner/部分状态。生成文档对44路径的映射是1个metadata引言、1个section引言、12个准确表行、30个仅父行，不把它解释为44个App缺陷或44项实际提示通过。来源：C4-R1/consumer-audit/SOURCE-VERIFY.json、schema-audit/FIELD-44.json、TWO-ROWS.json；实际校验见NEW-EVIDENCE.json。

**UNKNOWN**：C4完整主任务结果和实际编辑器/页面证据仍未回交；当前可见源码审计不保证最后发布组合不再变化，需其最终清单与实际消费者绑定后再合并。当前C4已释放平板并等待交接的回信不是设备运行通过。对应关闭材料见REMAINING-13.md，原owner不变。

**FACT**：schema说明已发leader；最新回源会话快照明确先保持未接受，未据发送或接收改schema-001状态。平台/OAuth只引用原PLATFORM-TASKS和OAUTH-CASES，未取得真实平台或明确账户同意，没有启动执行。来源：PEERS-LATEST.json及HANDOFF.json。

**INFERENCE（复盘）**：现有规则已覆盖本次“新静态/截图证据只补命中条件、未完成部分保持未知”的边界，无需新增永久规则。后续对应真实结果或明确范围记录到位后，再按原编号更新；本轮没有产品修改、重建、GC、9例或benchmark新执行。
