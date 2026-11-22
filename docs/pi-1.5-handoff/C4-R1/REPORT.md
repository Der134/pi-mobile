# C4本轮交付：原功能适配与098/115消费者核对

**FACT**：本轮按根AGENTS、MEMORY架构约定、原C4提示词、C1-R4指定输入与最新C1-R5消费者交接继续。原C4目录此前不存在，不把上游审计当成已有C4产品实现。开工双仓HEAD、34项输入完整SHA在INPUTS-SHA256.json；不修改共享pipocket、固定schema/生成文档、C1整表或旧审批拒绝目录，无git提交。

**FACT**：原编号两行回交见[TWO-ROWS.md](TWO-ROWS.md)，逐项44路径见[FIELD-44.md](FIELD-44.md)及完整JSON。保持原owner和FACT_PARTIAL，不擅自改C1计数。44条仍为1元字段、21容器、4引用、18标量/联合类型；这不是44个App错误。

**FACT**：现有App消费者是供应商凭证/Base URL表单与默认模型选择；普通扩展多行文本对话框没有models/schema绑定。审计未找到原始models JSON或schema-aware移动编辑入口，没有新增编辑器或GUI字段。表单提示来自固定ProviderSpec/EnvField和页面文案，不消费models.schema/生成文档。依据consumer-audit/REPORT.md、SOURCE-VERIFY.json及逐行源码摘录。

**FACT**：固定官方schema SHA为`c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75`，生成配置文档SHA为`1eb60b0f1faad6f9fffd62ea257b545dbc983dbe4c5decc4803b1a241d604155`。81个provider/model/modelOverride/compat顶层声明字段均有文档行；44特殊路径为12独立行、30父行、2介绍。引用已实际跟随，容器与叶字段判据分列。依据schema-audit/及FULL-FIELD-COVERAGE.json。

**FACT**：已安装VS Code1.144.1真实JSON语言服务在固定本地schema下对44条展开71处实例：71键悬停均为空说明，71目标键补全说明为空；30处有类型/枚举值候选，9个带描述对照正常返回说明。原始协议、样本、运行版本和SHA在editor-audit/。未执行GUI悬浮截图，该语言服务结果不冒充App消费或GUI像素。

**INFERENCE**：098/115目前可核准为固定资产的本地审计已知说明限制及现有App支持边界；没有证据把这些节点统一计为App错误。此处不宣称上游官方已声明全部44条为支持限制。若找到现有已承诺入口、具体字段说明契约并复现缺失，应重新分类；支持范围由C1合并时核准。

| 原C4功能 | 本轮结果与依据 | 边界 |
|---|---|---|
| powerline队列/stash/编辑器 | **FACT**：固定0.22.0的RPC终端custom分支修前不发选择框；最小包适配复用现有select及editorText，真实引擎红绿和最终源码见main-task/。 | **UNKNOWN**：独立debug安装拒绝，不能称Android页面通过。 |
| 模型/上下文/成本/cwd/git | **FACT**：适配从包本身buildSegmentContext取数并发出字符串widget；队列另用既有key隔离。未把App相似统计冒充扩展状态。依据main-task的补丁、状态帧与功能表。 | **UNKNOWN**：候选手机/平板实际布局与可见更新。 |
| 启停/偏好/会话/旧草稿 | **FACT**：独立复核抓到禁用后队列组件复活，真实红例后加既有enabled门禁；保留widgets偏好，取消/会话/重启等宿主复跑见main-task。 | **UNKNOWN**：设备新草稿、切换和页面复验。 |
| 配置读写协调 | **FACT**：顺序全局/隔离假项目写入及坏JSON保护有真实文件记录；跨进程受控交错仍可丢更新。 | **UNKNOWN**：共同提交入口尚缺；已交C3接口需求，见INTERFACE-C3.md。 |
| web-access | **FACT**：固定包经本地受控搜索/正文/source_check与无凭证公开样本运行，原始工具结果及错误在main-task；保留sourceInfo.path及/curator既有修正。 | **UNKNOWN**：候选App可见搜索/来源核验、收费供应商与全部真实网络条件；受控结果不冒称公网搜索。 |

**FACT**：本轮C4未修改App源码；候选基线为C3-R4的600项归档，完整SHA为`d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e`，资产为13/pi1.5.0。真实运行检查为dart analyze零问题、完整logic63/63、既有SettingsManager/ConfigStore/扩展UI三文件23项；命令cwd/退出码、原输出、600项前后源码SHA及假配置证据见checks/。新C3修订源码的消费者/资产映射单列LATEST-V2-BINDING，不把本轮旧源检查套在整份新C3源码上。

**FACT**：设备证据分列[tablet/REPORT.md](tablet/REPORT.md)。经C3→C2→C4明确交接，只读核对了正式1.4.4/253、pi1.3.0/asset12的实际目录、空表单及Base URL固定提示；没有配置保存。独立debug安装返回INSTALL_FAILED_USER_RESTRICTED，未换工具重试。正式包前后哈希、输入法和debug不存在均复读，设备已释放；手机没有操作。旧正式截图不能替代候选写回或适配设备验收。

**FACT**：本轮收尾另核对C3-R4/final-v2：源归档SHA为`9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`，APK为`c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`。11项配置/扩展UI消费者源码和25项引擎资产与本轮实际运行基线逐字节相同；两个变化位于chat_reducer及其C3中止测试。APK ZIP及资产绑定已核对。依据checks/LATEST-V2-BINDING.json及其时间标记快照；本轮未安装该v2包，也未对整份v2重跑本轮检查，不能把旧源63/63称作新包总验收。

**UNKNOWN**：仍缺候选手机/平板页面与字段保存复读、GUI编辑器像素（若属支持范围）、跨进程共同写入接口。各项所需证据见TWO-ROWS.json、FIELD-44.json及INTERFACE-C3.md；正式覆盖安装和恢复验证仍归W6-A。没有为清空表格新增验证器、编辑器、供应商或配置开关。

**FACT**：补丁、变更文件、原始红绿/工具结果及完整SHA按分项目录归档，根SHA256.json用于收尾复核。临时材料仅在本轮独占系统TEMP内，清理记录在checks、editor-audit、main-task与tablet的收尾文件；设备测试没有留下probe配置。失败尝试保留，未以换工具绕过拒绝。

**FACT**：main-task的专属TEMP已归档并复核，但其Remove-Item清理命令被自动审批审查以`CreateProcess Rejected: blocked by policy`拒绝，命令未执行，目录仍保留。没有改用Python、其他shell或其他agent代删；具体路径、范围校验和拒绝记录见main-task/cleanup.json。其余本轮独占TEMP的成功清理分别有各自证据，不能把局部清理写成全部清理。

**INFERENCE（复盘）**：本轮应保留的防错点是区分schema说明、结构补全与实际消费者；真实语言服务空说明不能按对象非空计数；终端界面适配必须复核既有启停/偏好；原子写入与跨进程协调要分别验证。现有AGENTS回源、范围、截图和证据规则已覆盖，不新增永久规则。
