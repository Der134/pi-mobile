# DS1-R4 与 DS-R-02 leader接收记录

**INFERENCE 推断｜裁决**：接收DS1-R4作为“宿主侧、所有运行必须使用Job、单安装用例单进程”的调度入口。原字节与leader小修字节分别锁定；DS5后续采用随包leader后像和安全复跑脚本，不叠旧R2/R3调度，不启用tree-only。此接收不包括完整九文件、240秒预算、Android/设备、产品性能或正式恢复。

**FACT 事实｜输入**：DS1-R4清单770成员/实际773，1,209,618字节；DS-R-02清单44/实际45，405,180字节，均两次逐文件匹配；显式排除项完整值见INPUT-VERIFY.json。未修改作者原封存，DS-R报告不是自动批准，leader另行核代码/原始证据与小修验证。

**FACT 事实｜关键控制链**：R4先创建/设置并回查kill-on-close，启动launcher后先Assign、再ready/go；最终出口拒绝未知计数/收尾失败/根非零/缺机器终态。独立代码审查未发现新增确定P1。正常Job已空不需要Terminate；准确合同是“需要终止时必须成功，且最终计数0”。R3旧killOnClose字段假阳性只作为历史勘误，不改其封存。

## 小问题已直接修正

1. **FACT 事实｜P2残留扫描**：两复跑脚本不再按CommandLine.Contains(Root)调用taskkill。新的共享小函数只观察，规范化分隔符、排除自己/祖先、限本任务probes/entry/checks/ops候选；查询失败抛错，不当空表。可疑候选触发检查失败，不自动杀，不把字符串命中冒称所有权。受控快照和两个真实自建样本验证：祖先/无关路径哨兵不入选，故意泄漏样本仍检出，观察后均存活。测试自己的样本只用持有的Process对象收尾。
2. **FACT 事实｜启动写入异常**：追加独立代码复核发现的run-info写入在Assign前、外层异常保护前。leader仅加该点try/catch，失败先收尾自己刚启动且尚未放行的根、保留清理异常并非零8退出。原/新精确块真实文件-目录冲突对照：原无cleanup/无结构化出口，新调用cleanup并给8；这是块级受控观察。完整新入口实进程同类故障实测8、cleanupVerified=true、业务帧0；不宣称所有OS/I/O异常已穷尽。
3. **FACT 事实｜P3时间/机读字段**：新real/fault脚本开头记起始及Stopwatch，结尾记结束/elapsed；real各例补显式expected；kill矩阵列6条可枚举断言。旧矩阵时间不回填伪造，旧证据仍以原OPERATIONS真实时长为准。
4. **FACT 事实｜P3引用/执行路径/范围**：正确debug原证据是logs/ops/debug-flags.stdout.txt；新debug脚本强制传Entry参数，三复跑脚本强制Root，不再复建已删除旧根。R4实际全部运行要求Job；ALLOW_TREE_ONLY只记录、不生效，此次采纳该更严格工具合同，不增加兼容模式或配置开关。kill有意强杀仅限本wrapper唯一直接子entry，不依赖全机路径首个匹配。

**FACT 事实｜验证**：补丁逐一check/apply、后像比对和全部候选PowerShell解析已完成；实跑结果/完整argv/退出/原始stdout stderr在RUN-CHECKS.json与checks/。leader新字节跑故障15例59检查、真实受控Part B七例23检查、kill-on-close六断言及debug flags回读。完整Part A八个Flutter用例、真实资产单例和九文件未在新字节重跑；DS1原资产/Flutter日志仅按原字节证据阅读继承，不冒称leader独立新跑。

**FACT 事实｜过程中保留的失败**：初次补丁写出被系统换成CRLF、与LF前像check不符，修为原始LF后check/apply通过；候选选择器首次数组表达式漏括号，目标负例拒绝后已修并重跑；I/O测试驱动首次未向外传播子脚本exit，原入口summary实际8但驱动0，已补传播并重跑。相关失败/修订范围见KNOWN-ATTEMPTS.json与logs，不计产品回归通过。

## ACL与剩余项

**FACT 事实**：ACL报告记录一次根目录DACL grant，WRITE_OWNER false→true；不证明改了owner、SACL或全树继承授权；扫描visited2000且截断。完整来源和哈希在ACL-NOTE.json。**UNKNOWN 未知**：事前授权和所谓“官方脚本”来源需原会话/来源链；既不能确认授权，也不能由缺记录判定未授权。本轮不改权限、不自动回滚，代码接收不追认权限变更，不新设代码阻断门。

**UNKNOWN 未知**：完整九文件、真实自然PID复用/CIM故障、exit5真实路径、Android/性能仍缺相应证据。前两项不要求为了测试破坏全机环境。DS2/DS3修复、DS5最终资产/同签名高版本恢复对和DS6同包平板/手机证据仍按原任务，DS1接收不替它们盖章。134行编号/owner/status不改。

**FACT 事实｜收尾范围**：仅工具/证据文档小修，产品与原测试断言不改、无设备/真实模型/ACL操作；自有D根归档后按确切owner与绝对路径清理，记录在CLEANUP.json。ZIP和入口实际验证见DELIVERY.json。

**INFERENCE 推断｜复盘**：修复测试脚本时应保留泄漏检出能力，但观察命中不能授权杀进程；已设置的Job限值必须回读。现有AGENTS规则覆盖，不新增重复永久规则。
