# C1-R4及续做包leader复核（2026-11-05）

**INFERENCE（接收范围）**：接收本续做的本地实验及可见截图证据，C1仍开放。依据是下列哈希、独立HTTP/GC和schema执行；没有独立重跑原R4全部37项新增满足场景，接收不等于确认全部119行在设备上成立。

## 实测与计数

**FACT**：收到时原R4的482项、续做包的185项逐项大小与SHA全部匹配。134个编号唯一，状态与原R4相同，为119本地、12部分、3未知；OPEN-ITEMS恰为15个未关闭编号，没有新增状态提升。依据：input-summary.json、R4-input-checks.json、followup-input-checks.json、coverage-check.json。

**FACT**：在新系统临时目录校验并解包固定W3资产和官方源码，独立执行原diagnostic-lifetime.mjs的whole/details/none三个Node进程，各1KiB预热及16MiB HTTP400，共6次真实回环请求、外部模型请求0。三种保留模式的断言均通过；主动保留全诊断约增加17.3MB，只有details或全部丢弃约增加0.53MB；撤掉引用后8轮GC中各WeakRef不可达。依据：commands.json、replay-summary.json及replay/lifetime-*/。数值是本次采样，不将Node heapUsed+external当完整进程RSS或全局预算证明。

**FACT**：独立执行9个固定上游已知差异，真实actual与规范expected均不同：3个meta-schema/vocabulary/format策略、2个跨draft、4个可选content断言。脚本退出0表示成功复现这9个已知差异，不能解释为9个规范案例通过。依据：replay/schema-boundaries/result.json和原始命令。

**FACT**：已目视续做包html-viewport-v3/session.png，1400×1000中CJK粗体和斜体可见；对应CDP记录显示weight700、italic及本地file请求，无脚本异常。本次没有再次开浏览器。该文件的可见DOM计数24与原1000条目案例属于不同观察，未混为一项；旧1000条目相关证据只是沿用，不冒充本轮独立执行。

## 直接修正

**FACT**：已将续做包提供的REPRO路径补丁应用到原C1-R4/REPRO.md，当前只将F:/codex路径改为本工作区交付路径；结果SHA精确为bc084b44ff5785c2f3e4daa7c4dc4ed9e1df6f93b59c6fd871121fe00a4159ef，和PATCHES记录相同。原件及原482项清单在before/，相应清单条目已更新，见doc-fix.json。补丁应用一度归一化行尾，已校正为原行尾后再按逐字节SHA核验，不扩大格式改动。

**FACT**：续做表中schema-007沿用的“NOT EXECUTED per user instruction”没有附可回源用户原话；已在三份当前JSON表改为实际原因“no reliable full comparator baseline”，保留UNKNOWN及全部计数。原件、替换位置与SHA在before/followup/及benchmark-wording-fix.json。未将worker记录中的指令归因当成新的用户指令；原R4历史材料保留。

## 剩余判据需要区分范围

**FACT**：ai-016原变更要求有界错误摘录不再持有它截取自的大文本；当前完整diagnostics中的error.message/stack仍有大文本，而只持有有界details时原对象可释放。固定diagnostics实现明确保存message/stack，源码和实验支持两者同时成立。

**INFERENCE**：完整诊断对象必须有大小预算是比该摘录独立性要求更广的产品契约，不应默认以截掉堆栈作为修复。C1需逐一核准四种有界路径证据，再按原文提出状态建议；本轮不直接提升ai-016，也不新增诊断截断功能。

**FACT**：9项schema差异存在于固定上游声明的已知限制；44个缺直接描述的schema路径来自声明字段、容器及ref遍历，不等于已经发现44个移动页面缺陷。依据：续做schema-boundaries、原R4/evidence/source-audit/model-field-guidance.json。

**INFERENCE**：C1应说明固定版本支持范围与真实应用影响，C4应在实际消费者中核对提示及字段；不为清空表格扩写完整验证器或新建移动编辑器。本地框架兼容、上游能力限制、外部平台和账户条件分别给可检验结论，状态变更仍须有依据。

**UNKNOWN**：最终C3组合/渲染与Android进程、外部OAuth、ARM32/macOS、C4消费、诊断契约、schema限制和benchmark仍按15行保持开放，需要对应真实平台/入口或明确契约材料。逐行负责人及下一步见REMAINING-15.md；C1-CONTINUE.md与CONSUMER-HANDOFF.md为可复制交接。

## 收尾及复盘

**FACT**：本轮没有改App、引擎产品或操作设备，也没有重新做App analyze/完整逻辑；产品与新增Dart运行次数均为0。原worker本轮临时根只读回查及leader自建根清理情况、最终哈希和共享App状态见FINAL-CHECKS.json、cleanup.json。此前审批拒绝目录未触碰，未提交git。

**INFERENCE（可复用教训）**：实验退出0与规范符合分开解释；保留原判据与更广产品预算的边界；修复说明也要验证最终字节。现有AGENTS的回源、范围及逐字节规则足够，不新增永久规则。
