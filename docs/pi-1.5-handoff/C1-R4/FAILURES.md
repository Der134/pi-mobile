# FACT 失败记录与处置

|原始证据|回源后的原因与处置|
|---|---|
|evidence/local.stderr|PI_OFFLINE使缺包安装分支不进入；移除该进程的离线标记、保留进程边界拦截后local-v3通过。不是产品缺包失败。|
|evidence/local-v2.stderr|命令引用错误，脚本未创建；未作为产品证据。|
|evidence/platform.stderr|命令存在探针看error而非status；替身原未给ENOENT。修正实际边界形状后platform-v2通过。|
|evidence/coerce.stderr|适配器TypeBox入口路径错误；按锁定包exports修正后45条通过。|
|evidence/transcript-official.json / v2.json|一次性断言适配器缺少匹配方法/嵌套subset语义；补齐后原24输入全部通过，原失败保留。|
|evidence/browser-v2 / v3|浏览器真实执行成功；旧解析器正则没接受pre的style属性，产生missingObservation。修正解析器，直接读取已生成DOM；截图和DOM未重写。|
|evidence/p2*.stderr|skills入口缺skillPaths；UI getter和无关command/shortcut边界未提供。按实际签名补齐，实际资源、格式化和Skill warnings分支未替换。p2-v5通过。|
|evidence/headers-todo-v2/cloudflare-workers-ai-messages.json|Cloudflare需要假account ID；未配置时实际返回Provider is not configured，无请求。加入隔离假account ID后真实Cloudflare请求通过。NIM/OpenCode已成功部分各有独立日志，最终冻结入口也完整运行通过。|
|evidence/config-schemas-official.json|14条成功；1条主题样本相对路径在迁移后无效。改为固定官方dark.json真实路径，单独重跑该条通过。|
|evidence/posix/deleted-cwd.json|DrvFS导入超时，原记录status null；后续相同W3归档在Linux本地文件系统解包，真实CLI guard exit1且可读提示。|
|evidence/pi-heap.stderr|初始断言误把整个diagnostics当作有界excerpt。读实际diagnostics.js后分别测完整数组与有界details.body；保留真实内存观察，不称完整数组已释放。ai-016仍部分。|
|evidence/FROZEN-VERIFY.json|73项缺失是旧@types/node/node v22.19重复子目录；逐项映射规范文件同hash。记录差异和新清单，没有补旧树、改资产或忽略校验。|

**FACT**：上述均未通过覆盖旧失败日志来制造通过。没有已确认产品缺陷对应的代码修复；本轮无App/引擎delta。**INFERENCE**：现有输入/来源/范围规则足以约束这些问题；后续如同一错误在已声明契约中复现，可推翻此“无需新增永久规则”的判断。

**FACT**：进度写入一度把原混合换行统一；收尾按写前SHA精确重建原字节，CHANGELOG仅插入本轮条目、TODO仅替换对应一行，未改部分字节保持。校验及窄diff见OWN-DOC-CHANGES.json/.patch；没有回退他人内容。
