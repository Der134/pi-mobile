# 平板实际入口与设备边界

**FACT**：本轮手机未操作。平板序列02888C1205441540由C3明确交给C2，C2于本轮明确转交C4短窗口；参考上游交接文件C3-R4/tablet-formal-gate.json、C2-R5/tablet-handoff.json。每次点击重新读取布局，阶段核验前台com.pipocket.pipoc与3200×2136截图；没有使用系统BACK。原始命令、布局与截图在本目录commands.jsonl及编号文件。

**FACT**：实际安装对象为正式版1.4.4/253，首屏显示pi1.3.0、assetVersion12；正式base.apk SHA256为`ca0176ef4d3b2f433b6ae5d317615184b3e20428d434d26d04719dd469d74bf7`。这与C3-R4候选1.5.0/asset13不同，不把本轮只读正式页面称为候选验收。依据BASELINE.json、01-initial.png、06-handoff.png。

**FACT**：实际路径为设置→供应商凭证→供应商目录→未配置的Anthropic表单→高级设置。14-form-visible.png可见固定Key占位提示，16-advanced.png可见“Base URL 覆盖（可留空）”；该表单没有models/modelOverrides/compat的专属控件，也没有schema/ref说明面板。源码对应consumer-audit/SOURCE-EXCERPTS.json中的providers_page.dart及ProviderSpec；未从截图推断其他未进入页面的全局不存在性。

**FACT**：本轮没有在正式配置页输入或保存。供应商卡的语义节点合并了整行，点行中心未打开表单；回源确认操作在行尾按钮后，按新dump的行边界与已目视按钮位置定位行尾，13-before-form-button.json与14-form-visible.png记录了实际成功入口。较早02操作因测试脚本没有兼容Android CLI大写CLICKABLE而在输入前拒绝；修正的是本轮探针，不是App。

**FACT**：本轮尝试安装独立com.pipocket.pipoc.debug以使用全新隔离假配置；设备返回`INSTALL_FAILED_USER_RESTRICTED: Install canceled by user`。原始输出为debug-install.stdout/stderr，退出码见commands.jsonl。没有换工具或安装入口重试，没有启动/部署假配置，没有覆盖正式应用。

**UNKNOWN**：候选页面字段保存/复读、powerline适配在Android的可见行为、web-access候选页面、手机布局仍缺设备实测；缺少可执行的隔离debug安装条件及对应入口记录。宿主测试与正式旧包截图不能关闭这些条件。完整复跑夹具在../main-task/DEVICE-FIXTURE.md；应在设备安装条件明确恢复且重新交接后续接，不自动重试本次拒绝。

**FACT**：已关闭未保存表单，通过应用内返回按钮及聊天导航回到原页面。20-restored.png已目视；正式包SHA前后相同、输入法仍com.iflytek.inputmethod/.FlyIME、debug包复读不存在。只生成过一个空的本轮系统TEMP，清理前校验其父路径/前缀/空内容后删除；仅删除自己尝试生成的probe-c4-ui.xml。结果见CLOSEOUT.json。未读、复制或写入用户auth/models/mcp或项目只读配置；未安装正式包、未提交git。

**INFERENCE（复盘）**：合并语义行的中心并不等于行内按钮的触点；应把实际截图、源码按钮结构与新布局共同核对，且保持“进入页面”与“保存成功”的证据分开。已有AGENTS回源、截图及最小改动规则已涵盖，无新增永久规则。
