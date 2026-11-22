# 最终产品差异（C4-R2）

**FACT**：冻结最终源码是 `hint-fix/candidate-source.zip`，SHA256 `fb2889dd533be2862c390bc0d09204fa88885686dbee30b84119a4f6a889ac14`；独立调试 APK 是 `hint-fix/pipocket-C4-R2-final-debug.apk`，SHA256 `a0ea70a13f3b89b46b3c163ef16b3493e3dd7a2eb658a9b3aca4cd5aebe0cab6`。实际设备拉回绑定见 `tablet/INSTALLED-LATEST-APK.json`。早期 consumer-fix、model-fix 各自绑定其阶段的源码和 APK，不能代替本最终包的页面结果。

**FACT**：由 C3-R4/final-v2 起点，产品仅改 `providers_page.dart`、`chat_page.dart`、`local_commands.dart`；现有提示测试修改，另增两个实际页面生命周期测试文件。SettingsManager、依赖、版本及25个引擎资产未改。三产品补丁、测试补丁、独立应用证明与602文件清单在 `hint-fix/`。

| 类别 | 修前真实结果 | 最小修改与判据 | 最终证据范围 |
|---|---|---|---|
| FACT：供应商表单生命周期缺陷 | 平板两次保存后 `_dependents.isEmpty` 红屏；第二次 URL 精确且完整 models 写盘正确。真实 ProviderCatalogPage/SettingsManager 本地复现首个错误为控制器过早 dispose | 等实际 ModalRoute.completed 后按原序 dispose；写入仍走 SettingsManager | 早期 provider APK 保存/清空绿例在145/151；最终包同入口须另看 latest 实测记录 |
| FACT：聊天模型选择器生命周期缺陷 | 178显示 override，182显示自定义模型，183选择后184红屏；设置实际已写入。真实 ChatPage 本地复现控制器过早 dispose | 等实际搜索对话框 ModalRoute.completed 后 dispose；不改模型目录、选择语义或设置入口 | `model-fix/` 红绿输出；最终包实际选择与设置复读另列，不将父容器显示算成44独立字段支持 |
| FACT：websearch 用户提示机制错误 | 195实际页面称“终端 curator”；固定0.46.0启动本地浏览器页面，实际引擎日志记录 spawn xdg-open EACCES，空 curator 结束后还有第五次受控模型请求 | 纠正为本地 curator 浏览器页面、App缺自动打开入口、命令转发且可能触发模型回复。来源路径判断、curator配置分支和转发均不变 | `hint-fix/` 提示测试修前红→修后绿；最终实际页面须用新APK截图。没有新增浏览器或编辑器 |

**INFERENCE**：两处生命周期的首个异常、SDK completed 契约与极小等待修改的红绿差异支持过早释放控制器的归因；最终同源同入口再次出现 disposed 异常时须重新排查。截图只证明页面现象，不独自证明根因。

**FACT**：R1 main-task 报告将 `/websearch` 机制描述为终端/custom-noop，此处明确更正。固定源码 `web-prep/closure/fixed-index.js` 与 R2 真机实际命令证明其本地浏览器 server 及 xdg-open 分支；`/curator off` 写 workflow=none，和 websearch 浏览器入口分开。R1冻结原件保留，不暗改历史证据。

**UNKNOWN**：完整 curator 浏览器界面是否纳入正式移动端支持，缺支持范围和实际打开/操作证据；本轮不为此新建编辑器或浏览器。聊天页通用页脚仍称“/本地命令零费用”；本轮实际扩展可通过 triggerTurn 发起模型回复，因此不能用该页脚声称所有扩展 slash 命令都零API请求。历史 chat_page 注释仍有“终端”措辞，不进入实际修后提示。

**FACT**：44路径分类、ref展开、结构提示与文档/LSP原始结果沿用冻结R1；固定schema和生成文档没有改写。App既有静态供应商表单不加载这份schema，模型选择器显示引擎目录结果，没有 models 原始 JSON/schema-aware 移动编辑入口的证据。完整 JSON 保留与容器的间接显示，不证明每个嵌套字段可由GUI编辑。来源见 `FIELD-44.json/md`、`TWO-ROWS.json/md`、`EXTERNAL-CONSUMER-BINDING.json`。

**UNKNOWN**：C1仍须明确嵌套GUI支持范围；外部语言服务有71位置真实响应，外部GUI悬浮像素未测。没有来源可将每个空说明称为上游官方已确认缺陷。原098/115编号、owner及FACT_PARTIAL不由C4擅改。

复跑步骤：

1. 校验最终源/APK/25资产与固定schema、生成文档的完整SHA；只使用独立debug假配置包。先核设备交接、前台包名及截图尺寸。
2. 从供应商目录的既有 OpenAI 更新表单输入自产假key与回环URL；提交前精确复读文本。保存、清空分别拉回真实models并运行 `consumer-prep/verify_models.py`，截图正常返回页；每次点击重新dump，禁系统BACK。
3. 启动实际引擎，从聊天模型按钮搜索 `probe-c4-r2-model` 并选择；截正常返回页，从debug实际settings复读 defaultProvider/defaultModel。真实UI字段与宿主假RPC分别说明。
4. 用 `web-prep/` 固定闭包和只监听回环的自产模型/SearXNG server，在新的空会话发送唯一受控样本。记录 fetch_content/web_search/source_check 各ID的实际工具结果；source_check 的 unclear/0.30 不写成主张已证实。
5. 通过实际 slash 入口执行 curator off、websearch，核修后浏览器说明和后续模型请求数；本地server、引擎日志、会话和截图分别取证。收费供应商/完整浏览器/手机结果不由此替代。
6. 运行最终源码绑定的analyze、三例页面测试、受影响提示测试及完整logic。正式覆盖升级归W6-A；恢复本轮输入法、reverse、独立假配置并复读。只清理本轮已核实TEMP；被审批拒绝目录保留，不换工具重试。
