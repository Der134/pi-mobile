# DS3 / DS4 独立回源审核

**FACT 事实**：本次仅审核交付与有界脚本逻辑，未修改产品、原交付内容、正式/调试App或设备；没有运行重资产全套。DS3动态反例使用明确模拟的命令/界面驱动，不能当设备成功证据。实际工具卡节点形状另从leader已归档真机JSON读取。原始交付仍保留。

**INFERENCE 推断**：DS3宿主链路/trace复原可作为局部证据，但其交给DS6的设备脚本必须返工后再执行；现版本可能在失败后发送，也可能把仍运行和缺终稿判为PASS。DS4已有包/页面后像可继续作为待集成输入，但其资产合并说明不可照抄。最终源码/设备行仍开放。

## DS3：阻止设备脚本直接派发

### R3-1（P1）：布局失败复用旧文件，最后focus成功掩盖失败，发送门仍允许

**FACT**：`deepseek-workers/DS3/tools/ds3_device.py:99`使用可重复目标文件；`103–121`两次CLI失败后仅判断`target.exists()`，未要求本轮code=0及本轮新文件。`snapshot:150–152`随后调用`assert_foreground`，其focus成功会成为命令日志最后一条。`device_gate.py:78–90`只看最后一条，不能看到前面两次失败。

**FACT**：独立无设备反例在旧目标JSON存在时让两次CLI都退出1、focus退出0，调用原`Device.snapshot`与原`Gate.gate_send`后得到`gateResult=allowed`，最后日志是focus/exit0。完整代码与结果：`DS3-script-probes.py`、`DS3-SCRIPT-PROBES.json.failedLayoutStaleSendGate`。未对设备发送任何输入。

返工条件：每轮采集用新目标或本轮nonce，并只接受该轮成功返回及有效结构；失败必须抛出/锁存失败状态，不被后续只读成功消除；一次明确恢复采集成功才可解除，最后一次真正点击发送用同轮精确文本/假provider/模型/前台/来源验证。新增“旧JSON+CLI失败+后续focus成功”负例，断言零发送；不要只测纯Gate假snapshot。

### R3-2（P1）：验收分支存在可重复假绿

**FACT**：`ds3_case_b.py:250–260`把`stopGenerationVisible=true`记为`STILL_RUNNING`后正常return，`272`最终仍写PASS；未要求B10失败。独立模拟B用例执行原`main()`得到exit0、status=PASS、classification.B10-large=STILL_RUNNING、finals=[]、finalLine=false。

**FACT**：`ds3_case_a.py:125–151`在三个FINAL标记存在、但assistant终稿始终找不到时，八轮下翻后仍可`COMPLETE_OFFSCREEN`→PASS。独立原main模拟得到exit0/PASS、finalLineFound=false。`ds3_case_b.py:167–174`仅返回imageHints计数，零图不阻断；同一个B反例中imageHints=0而B5=PASS。来源：`DS3-SCRIPT-PROBES.json`的A/B两项。

返工条件：仍运行、终稿未找到、任一工具缺终态/图片，均非PASS；仅“可能在屏外”不能证明存在。按本轮请求/tool id与mode关联卡，避免旧success卡给error/large凑三个FINAL。以明确的状态枚举导出退出码和case结果，并对上述三种假绿留独立负例。

### R3-3（P1）：选择器和夹具预期与真实页面/响应不符

**FACT**：`ds3_device.py:163–164`只将`node.text`加入texts，但工具卡/引擎就绪文案在content-desc。实际归档`lead/direct-fixes/phone/sequence-error-final.json`确有FINAL-C的desc，经原snapshot解析后`texts`没有FINAL-C，`modelLabel=null`，providerButton仍为probe-c1-r2。该原JSON SHA256=`a5ca0ec8a0fac591f395dcfd27aa8e13697071df81694df2d53a904498311206`；结果在`DS3-SCRIPT-PROBES.json.archivedUiSnapshot`。

**FACT**：`ds3_device.py:167–170`只从空会话“引擎已就绪”提示推模型，后续成功后该提示消失，模型并非从实际持续存在的模型入口读取；`Gate.check_snapshot`不校验providerButton。真实用例中的`probe-c1-r2`不是能用`c1-r2`字符串替代的provider绑定。

**FACT**：A的`125/139`、B的`223/229/246`搜索`FINAL large`，而原faux响应是`C1 final large`，区分大小写；B的`209–212`要求error三个FINAL，但原probe对mode=error且label=B明确抛`C1 error B`（`C3-R3/c1-device-fixture-slow/probe-c1-r2.ts`），只A/C有FINAL。正确语义不能随脚本预期修改。

**FACT**：B的`NAV.chat:32`同时接受“会话”和“聊天”；`clickable_by_labels:49–59`要求唯一。归档真机导航两者同时存在，因而在正确页面上也会匹配两项；即使放宽唯一性也可能进会话列表。`Device.screenshot:84`硬编码手机尺寸，A/B调用未传平板实际尺寸，虽`PHONE-TABLET-CASES.json`列平板1600×2560，脚本对平板会被尺寸门挡住。

返工条件：使用已归档真实节点写snapshot/选择器单测，工具desc与assistant text分别保留并解析；模型/provider从稳定且真实的RPC或可见入口读回，不能用空态代替；正确终稿大小写、error的A/C成功+B失败、明确“聊天”导航、按config和实际截图核双设备尺寸。重新跑完整A/B脚本逻辑负例，而不只是dry-run和Gate10例。

### R3-4（P2）：原复现条件与脚本观察链有偏移

**FACT**：`ds3_case_b.py:216–238`在large发送之前找`FINAL large`，并在6次上翻后再下翻最多12次；这会改变“error浏览上翻后直接large”的条件。截图函数返回路径后脚本自动继续，未给DS6或leader目视闸门。B序列本身不采SIGTERM/writer-close/后代，报告将这些列UNKNOWN是正确的，不能由当前case PASS补成生命周期关闭。

返工条件：把“上翻后直接发送”和“先回到底部”做独立对照；按原设备条件执行，截图节点允许操作者实际看图后继续；进程与帧关联由明确采集脚本补齐，不从页面推定。root已提供的185秒失败与新成功都保留。

### DS3可以继承的局部证据与清单问题

**FACT**：复原的两份trace各96行，SHA256分别为abort `d00f00ae8f03d1776a377bbe40918eee4e9b606ec3f120cd793b2fdfa9652434`、success `983cd844b1e7140d99f0d93aabe83fb8a9fc33a266ec80b3ca5a76f26fd49c65`，与`C3-R4/input-check/trace-verification.json`记录吻合。本次未复制不安全trace-life/trace-v2；未据此声明新的设备通过。DS3明确无产品补丁和61/63，不能改说全部检查通过。

**FACT（root已核）**：本轮root双读原清单发现DS3的`checks/SHA256-VERIFY.json`内容不匹配登记摘要，其余受查文件匹配，详见本目录`DELIVERY-VERIFICATION.json`。原交付“全部双读一致”不能直接沿用；由DS3在保留旧清单/失败后解释变动和冻结一版自洽清单，不把最新文件覆写当原结果。

## DS4：包证据可复用，合并说明必须纠正

### R4-1（P1）：把独立npm包后像误指向pi.tgz，且提示回原W3基线

**FACT**：`MERGE-BOUNDARIES.md:34/52–53`指示DS5以原W3 pi.tgz为基线重打并要求包内powerline后像；但同文件`39–46`明列扩展在`C3/fixed-npm.tgz`的`npm/node_modules/...`。本次直接读取W3 pi.tgz成员，包含pi-powerline-footer的数量为0。DS4的`REPORT.md:10`也确实分列两个归档。

**INFERENCE**：照其合并说明可能未更新真正运行的powerline包，并把schema14本地修复覆盖回原引擎；这取决于DS5是否另行纠正，不能仅凭“重打过pi.tgz”通过。应明确：引擎以已核schema14为基础合局部route等；扩展按独立npm资产/真实托管路径打入DS1+DS4后像，并证明用户选择该资源时最终运行入口摘要正确。旧输入归档不改，最终引擎/扩展资产均有新摘要和来源。

返工条件：DS4/DS5修正INTERFACE/合入步骤，写清实际资源consumer和部署位置；DS1新writer后像必须与006a前置衔接；DS5最终包与设备读回分别核引擎schema和实际powerline入口，不能把文档纠正当已经集成。

### R4-2（P2）：注册计数、接受状态和环境归因口径

**FACT**：直接复算`checks/P2-six-load.json`：无扩展基线10 tools/2 commands，全量34/44，六包新增差集24/42。逐包新增数之和也是24/42。因此`REPORT.md:11/36`的“六包加载注册34/44”应写成“合计34/44，含内建10/2；六包新增24/42”，不改原始JSON。

**FACT**：`REPORT.md:69/160`及`MERGE-BOUNDARIES.md:3`称“已接受候选/输入”；此交付仅提供重放与后像，没有leader接受决定。应写“固定/冻结候选待审核”，交付不能替leader批准。

**FACT**：`REPORT.md:173–174`把“两个重资产失败因此被并发压力杀死”列FACT，但报告同节又列确切系统/杀软/看门狗原因UNKNOWN；当前事实只有并发进程、exit-1与低负载重跑63/63。因果应保留INFERENCE；不能把相关性当系统杀因已证。

### R4-3：两条局部文案确需修，root可独立窄补丁

**FACT**：冻结App`app/lib/ui/engine_page.dart:911`称web-activity“按widgetKey显示”，固定web源码`C4-R2/web-prep/closure/fixed-index.js:27231`初值false，`27442`按该门更新，仅`27992–28002`快捷键切换，`28026`会话重置false。建议“RPC默认不发送web-activity活动组件，检索结果见工具卡”。这不增加缺失的RPC开启能力，不关闭web-access UI主功能。

**FACT**：同App`engine_page.dart:912`暗示App消费PI_SUBAGENT_ASYNC_JSON前缀；实际`async_runs.dart:286/295–325`从运行目录status.json.state取权威状态，App没有该前缀解析器。建议“异步任务状态与结果从运行目录读取，见异步任务视图”。不据此证明设备委派或结果已验收。

**FACT**：44路径仍44行，分类1/21/4/18及原owner/范围保留；`FIELDS-44.json.summary`清楚标出GUI编辑器未验及运行证据继承。DS4没有把71位置重新执行冒称本轮结果；受控search、公开IANA成功和openai无凭证失败分开，四RPC原语也与rpiv-ask实际只发select/input分开。本次没有发现需因这些边界返工产品的证据。

**FACT（root已核）**：DS4原清单97项匹配，但`checks/P11-delivery-verify.json`未登记，原树完整性声明须补齐范围说明/一版冻结清单。详见`DELIVERY-VERIFICATION.json`。

## 建议回给DeepSeek的精确后续

1. DS3：先停止派发旧设备脚本，修R3-1/2/3/4；先提交无设备负例（失败后零发送、无终稿/仍运行/缺图非PASS、真实desc/稳定模型、正确error、双导航/尺寸），再由DS6在最终候选执行。保留宿主既有证据，无可靠产品红例时继续无产品补丁。
2. DS4：仅改合并说明/计数/接受状态/归因口径及清单；不要为两个文案问题自建新框架或重做包功能。root小补丁另交DS5。
3. DS5：修正实际引擎与独立扩展部署来源，不从W3旧pi.tgz抹掉schema14；只合leader接受的具体版本。
4. DS6：在DS3新版脚本和DS5绑定到位前不执行旧A/B；维持原设备、授权和外部平台未知，不能靠脚本假绿关闭四行。

**FACT**：审查模拟运行时新建TEMP为`C:/Users/12648/AppData/Local/Temp/pipocket-review-ds3-mmujfl9p`，其中无真实设备/凭证数据，保留供root复核后按自有路径清理。首次导入额外产生的两个case pyc已精确删除，原交付自带device_gate/ds3_device两个pyc哈希仍与原清单相同；复跑脚本已设置dont_write_bytecode，避免再写原交付。
