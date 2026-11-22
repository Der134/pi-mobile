# 给原C2会话：C2-R5完整续做提示词

**INFERENCE（模型建议）**：主任务使用ChatGPT gpt-6.1-terra，思考xhigh；需要独立判断加载链或集成边界时用gpt-6-astra/xhigh复核。DeepSeek V4.1 Flash 1017适合只读哈希/许可证来源映射/矩阵核对，开启界面提供的思考选项，不假定存在xhigh。该建议是按任务分工，不是模型测评。

将以下全部步骤交给原C2会话：

继续PiPocket C2，交付docs/pi-1.5-handoff/C2-R5/。目标是让固定lens在Android上完成真实能力闭环及可恢复的资产部署；不是继续重复宿主已通过项目或仅重建基线。先读F:/workspace/pi-mobile/AGENTS.md、PROJECT、TODO、MEMORY架构约定，C2-R4/resume-20261105与continue-20261105报告，以及lead/C2-R4-review/REVIEW.md。根C2-R4报告已经标为首次历史阶段，不能再按其“未产出Android”描述忽略后续构建。

1. 核对双仓状态和已有后续交付，冻结输入及依赖哈希。已有55项增量、1,633项resume、两份相同Android CLI、ELF检查、固定npm/W3资产、LSP包和候选lens补丁均可复用。leader只补入口说明及许可文本索引，旧原件在lead/C2-R4-review/before/；不要把这项已解释变化判产品漂移。
   验证：各版本和hash、source tag/commit、Cargo.lock、两次构建链及实际APK条目可对账。不要为了改名重建相同217包，除非修复实际改变输入。

2. 首先在你实际执行命令的入口做只读预检，记录工具绝对路径/hash、devices、加速检查、必要网络、退出码及原始输出。leader当前原生及Desktop Commander均看到手机3B1647011PA00000、加速可用，未列出平板；这是时间点证据，不能代替你重查。Desktop Commander的在线提示不等于ADB成功，必须在该入口实际执行命令。不要杀共享ADB或改全局虚拟化/安全设置。失败先确定进程环境边界，继续不依赖它的工作，不能再次只交“环境受限”而重复已完成宿主实验。
   验证：选定确实能访问ADB/所需加速的授权入口。先申请现有C3→C2→C4设备交接；未交接先做隔离开发或专用模拟器，不争用手机。只在原批准范围操作设备。

3. 复用固定资产，在新系统临时目录构建隔离候选。pi1.5.0/asset13，lens4.4.8，ast-grep0.51.0，TypeScript5.9.3与typescript-language-server5.3.0。C3最新冻结接口、startup是否纳入和C1当前产品补丁须逐项核对，不重复应用已在源中的补丁；C3-R3主包已经含C1-R2，C3-R4另在修取消，不能用旧stable基线冒充最终组合。
   验证：补丁check/apply和最终源码/资产/锁清单；C2变更和C3变更不互相覆盖。引擎进程仍只由EngineService管理，配置写入遵循SettingsManager。

4. 先定位tree-sitter初始化失败，不能预设缺语法。leader在Android夹具的内层fixed-npm.tgz验证到运行时和TypeScript grammar；原stage脚本会解包内层。逐项记录Android实际文件存在、SHA/权限、真实解析路径、包exports/模块求值、运行时WASM初始化与语言grammar加载。固定lens索引62217附近把不同阶段压成统一失败文本，需要用已有debug入口或隔离诊断补丁保留原error/stack和阶段；诊断补丁、日志及正式产品补丁分开。
   验证：同一设备/Node/样本上可复现失败及修后真实解析；包内文件存在不能替代设备加载，Windows成功不能关闭Android。若模块求值失败有会话锁存，修后在全新会话/进程复测，不被旧缓存掩盖。

5. 解决真实lens的诊断文件确认问题。区分直接LSP协议TS2322、lens导航成功、lens_diagnostics确认及辅助扫描覆盖；四者不互相代替。按源码和原协议核对didOpen/URI、项目trust、TSSERVER_PATH、服务启动、诊断发布及等待预算。冷服务和热服务分开记录，不能拿第二次较快说明延长wait解决问题；不要统一拉长超时掩盖原因。
   验证：固定已知错误样本经lens_diagnostics显示目标文件已确认并返回TS2322；未确认/等待耗尽/辅助runner未跑或不响应仍明确写覆盖不完整，不能称零问题。

6. 复用continue的动态诊断身份夹具：先从该次真实lens输出取得路径、行号、rule、tool和消息且确认数大于0，再分别执行defer和suppress。静态host-mark-input不是原动态调用序列，不照抄假身份。核对defer的会话状态、suppress实际写入与恢复后的文件字节；刷新后诊断和标记状态按固定契约检查。
   验证：Android实际调用原始RPC、诊断身份与文件前后diff/哈希齐全；不能编辑状态文件伪造成功。

7. 交付真正的部署路径，取代手工App私有目录夹具：固定CLI、Node执行JS入口、LSP、运行时WASM/grammar的校验、安装、版本切换、缺失/损坏恢复及进程环境。沿现有资产机制做最小适配；不长期依赖桌面PATH、Windows.cmd、Termux或用户手动复制。Android运行native可执行文件位置与权限要按实际系统约束验证。
   验证：从干净隔离安装、再次启动、资产升级和有界损坏样本恢复均可复跑；保留用户数据及配置。新增分发依赖只限已授权lens适配所需，不加无关库或开关。

8. 逐一完成13工具：pi_lens_activate_tools、ast_grep_outline、ast_grep_search、ast_grep_replace、lsp_navigation、lens_diagnostics、lens_diagnostic_mark、symbol_search、module_report、project_report、read_symbol、read_enclosing、effective_config。替换预览/实际写入、defer/suppress分开；read_enclosing选函数内部真实位置，不能用函数外“未找到”当成功；冷索引的初始状态、有限等待及最终结果分别记录。
   验证：每工具绑定真实Android输入/后端/原始输出及可检验预期。功能错误、覆盖部分和未执行各自保留，不凭外层进程exit0升级业务状态。

9. 在专用样本故障注入缺CLI、错误ABI、不可执行/不可写、缺语言服务、untrusted项目、缺/坏WASM或grammar及启动/取消/退出。不能在用户真实文件或正式包构造破坏；限制索引根、验证cwd/trust和符号链接安全。恢复后重新运行正常用例。
   验证：错误能指向真实阶段且不会伪报干净，进程/后代和临时资源有退出观察；pending为空不等于writer close或进程退出。

10. 完成许可材料对账。217个Compiling包不是最终链接/分发闭包。leader已按15个crate的确切VCS提交补取文本候选，并将7工作区包映射到源归档根LICENSE；复用lead/C2-R4-review/upstream-notices.json、workspace-license-mapping.json与原文，不再重复说“没有文本可查”。核对根文本与实际子目录适用、实际分发组件、所有额外notice；继续LSP bundle/Node/WASM及语法等依赖来源和版本。不要只交SPDX字符串或拿通用MIT模板冒充版权原文。
    验证：每个实际分发组件有版本/来源/hash/许可证原文/notice及映射依据；疑问保留为明确待审核项，不能以文本取回宣称法律审核或发布许可完成。

11. 测量绑定实际候选的APK条目增量、安装占用、冷加载/冷索引、峰值与稳定内存、退出释放及慢请求时App交互。此前APK相差74字节源于布局/填充，不能当通用体积增量。构建前台执行、确认成功标志后复制，按项目规则核对ZIP、镜像/交付/设备拉回APK哈希。加速检查通过仍需专用AVD实际启动验证；失败保留日志。
    验证：模拟器结果与手机/平板分列，运行架构及translation明确记录。完成交接后在实际可连接的手机和平板验证；未列出设备就给所缺证据，不推断物理断开。正式签名/覆盖升级/恢复仍归W6-A。

12. 交REPORT、补丁/固定资产与部署脚本、13工具矩阵、许可映射、环境/资源记录、原始证据、可复跑入口及完整SHA。对最终冻结候选运行必要专项、analyze和完整逻辑，数字按实际记录；复用未变旧检查须明确来源，不冒充本轮执行。每条实质结论用FACT/INFERENCE/ASSUMPTION/UNKNOWN，未知写关闭材料。
    验证：共享App无越界改动；只清理本轮已校验临时根、debug包及probe配置并复读，恢复设备基线。历史被审批拒绝目录不改名、不换工具重试；跨命名空间stat看不到不等于已清理。无需git提交，不因局部成功宣称C2/一期完成。现有规则足够则不加永久规则。
