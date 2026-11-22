**FACT 事实｜来源说明**：以下是先完成的 DS1 专门审查原文副本；其中“其他 worker 不重发”等阶段说明只指该次子审查。当前总体派发、各 worker 接收状态和清理范围以本包 REVIEW.md 为准。

# DS1 R3 接收审查（2026-11-06）

## 裁决

**INFERENCE**：接受“安装类调度无可证Job即拒绝”的硬规则；R3入口实现暂不接收为DS5标准调度。阻断来自确定的Job结果门与启动握手失效，不要求先制造自然PID耗尽或真实CIM现场故障。完整套件/设备性能另行验收。

**FACT**：275个列明成员/实际277文件双读全部匹配，当前最终核验记录绑定正确；清单自身及最终核验文件按scope排除。INPUT-VERIFY.json保留完整哈希。原R3交付未修改。

## 已成立的改进

**FACT**：父代当前CreationDate及子创建时序校验已补，旧父PID误纳形状被拒绝；Job+握手框架已加入。原真实短命中间父场景记录terminated=true、activeAfterTerminate=0，正常残留记录activeAfterRun1→activeAfterLeftoverCleanup0；被观察写入文件及+8秒记录已归档。真实安装92642ms及新进程受害者218ms只证明这两例，报告未声称整套绿。

**FACT**：注入查询/收尾故障与真实进程场景已在报告分列；R2时间基和清理统计说明有更正。其余自然PID复用、真实CIM失败、入口被强杀的机制实测仍列UNKNOWN，没有自批。

## 具体阻断

1. **FACT｜Job API结果只记录、不决定出口**：硬超时在cleanup门之前直接124；正常出口未要求最终Job活进程为0。精确原尾部执行得到：terminated=false/active1/cleanup=false仍124；普通残留终止false且active1仍0；Job查询null仍0。JOB-GATES-CHECK.json保留同判据反例。
2. **FACT｜leader已直接小修出口候选**：DS1-job-result-gates.patch与Run-IsolatedHostCase-job-gate-fix.ps1加入这些状态的拒绝门，另校核killOnClose。Parser0，六组实际原/新尾部脚本块的受控状态检查通过：三类错误及killOnClose失败分别拒绝，已知干净正常0、干净超时124保留。这里只测判据，不是实际Job API/进程杀死或全入口验证；握手和异常生命周期仍待DS1。
3. **FACT｜握手失效仍放行**：原代码仅handshake=true时拒绝未纳管；handshake=false/assigned=false/不允许tree-only仍写go，已以原代码块和内存替代写入函数复现（HANDSHAKE-CHECK.json）。launcher等待600次后goto run也是失败放行；秒级stamp同Phase/ResultDir可能复用旧go信号。不能把纳管前失败仅靠末尾非零弥补，因为runner可能已执行。
4. **FACT｜kill-on-close设置失败未启动前拒绝**：SetInformationJobObject返回false只记summary，仍可创建根。需启动前硬门及明确句柄生命周期；正常独立pwsh进程退出会释放其句柄，但此事实不能代替设置成功验证，也不证明入口被强杀场景已实测。
5. **FACT｜错误路径仍需完整收尾**：当前观测失败早退、信号文件写入异常、纳管失败等分散路径未有统一完整收尾证明；其握手超时可自行运行会放大该风险。成功返回空过程视图仍可被当作tracked进程全空，最终权威Job计数必须闭环，不能仅依赖CIM枚举。以上并非已观察到真实设备/产品泄漏。

## 关闭条件

**INFERENCE**：DS1-R4只修本轮确切门：每次独立信号、等待超时/未ready/未纳管绝不运行，Job配置失败启动前拒绝，已纳管后有界终止并确认Job为0，查询/终止失败非通过，异常和句柄释放可追踪。保留原已有绿例，补精确失败原因及无业务执行/无后续写入的负例，避免再用更多同类正常绿例代替故障门。

**UNKNOWN**：真实入口被终止时kill-on-close的本轮效果仍需自有受控样本；自然PID复用和真实CIM故障不要求破坏环境制造，构造/注入的同判据验证可接受但必须标范围。完整9文件、240秒预算是否足够、Android墙钟及最终设备/正式恢复均不由此次入口审查关闭。

**FACT**：续做提示词DS1.md及DS5接收通知在本目录；其他worker继续已派任务，本轮不重发。审核只用D盘环境入口，未运行真实Job/CIM/kill/设备或模型请求，未新建需递归清理的隔离树。仅新增文档/判据小修候选及受控脚本块检查，原封存和共享产品不改。

**INFERENCE｜复盘**：记录API返回值不等于检查，超时也不能覆盖清理失败；握手等待耗尽应拒绝而非执行。现有证据和失败纪律已覆盖，不新增永久规则或修改长期记忆。
