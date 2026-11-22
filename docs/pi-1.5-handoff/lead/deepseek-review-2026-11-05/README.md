# DS1–DS4 leader审核结论与下一步

**FACT｜审核决定**：当前不批准DS1–DS3整包通过或直接交DS6执行设备脚本；DS4既有局部功能证据可保留，合并说明按本目录勘误副本执行。不是判四份工作无效，原有健康路径/宿主结果仍保留其证据范围。来源：本目录各REVIEW、PROOFS和DELIVERY-VERIFICATION。

| 对象 | 本轮可确认 | leader决定 |
|---|---|---|
| DS1 | 76清单成员双读匹配；真实App启动入口在helper失败时绕锁写入，外部pi随后覆回，原断言失败 | 不批准共同锁完成；返DS1-R1 |
| DS2 | 628清单成员匹配；Linux局部安装证据可保留；真实reset无法解除多备份lens故障；设备验收脚本多项误绿/未校验删除范围 | 安装恢复与脚本返DS2-R1；不交DS6执行原脚本 |
| DS3 | 宿主链路与两份96行trace绑定有局部证据；无产品补丁；发送门和A/B设备判据可重复假绿 | 原设备脚本拒收；返DS3-R1 |
| DS4 | 97清单成员匹配；六包新增24工具/42命令，34/44含内建；独立npm资产与pi.tgz被说明混淆 | 保留局部证据；已做文档勘误及两行App文案补丁，最终组合仍待验收 |

## 1. DS1：共同锁仍能丢更新（P1，阻止合并）

**FACT**：DS1 files/app/lib/engine_service.dart:1559–1599的启动事务允许allowIdleFallback，失败后仅凭本App本地进程状态退回裸写。该状态不能证明另一个pi进程未持锁。本轮真实EngineService入口、受控native/主引擎替身、真实pi FileSettingsStorage持锁9秒；约第7秒锁仍在，App写shellPath/npmCommand；pi提交后两个键丢失，App却running且startError=null。root独立复跑的产品测试exit1。来源：DS1-ROOT-REPRO.json/.stdout、DS1-ROOT-REPRO-COMMAND.json。

**FACT**：settings_file_lock.dart:40先打开readline，43抢锁在try/finally之外；失败后仅设exitCode而未关输入。直接原Node程序约第7.068秒仍活着，父关闭stdin才exit2；完整入口用例30秒超时。原harness的“超时持锁时失败”记录并未证明失败发生在持锁期间。来源：DS1-LOCK-FAILURE-HANG.json、DS1-REAL-PI-TIMEOUT.log、DS1-REVIEW.md。

**INFERENCE**：这是共同互斥合同缺口，需要DS1修事务退路和资源生命周期，不能作为leader顺手改一两行而跳过跨进程回归。原17协议/14组场景未覆盖的边界不能被通过总数掩盖。

## 2. DS2：恢复路线和设备脚本拒收（P1）

**FACT**：原EngineSetup.resetEngineAssets只调用forceResetBundle重置pi/npm，不处理lens。实际原installer在dest缺失且两份lens-old存在时，reset前后都报“旧资产恢复状态不明”；两份残留仍在。不是只改错误文案即可关闭。来源：DS2-RESET-PROOF.json/.stdout及DS2-REVIEW.md。

**FACT**：原设备脚本仅hash本机APK，安装的另一版本也可preflight PASS；workspace='/'被接收并生成rm -rf /；旧host事件可作为fresh，全部tool_result改isError=true仍matrix PASS；只有旧fixture_final也能结束新运行。本轮所有这类反例使用拦截transport，没有执行删除/kill/adb。来源：ds2-proof.py、DS2-PROOFS.json，root复跑exit0是“反例成立”，不是产品通过。

**FACT**：脚本还直接通过run-as启动Node RPC并重用追加日志，PID清理只看数字，不能证明最终App的EngineService安装/启动/渲染链。CLI诊断可单独标注，不能据此填App设备行。源码定位与返工条件见DS2-REVIEW.md和RETURN-DS2.md。

**UNKNOWN**：17npm包/290crate/18wasm/25TLS许可材料是否与最终实际分发/链接输入完全闭合，本轮只独立核了交付摘要和部分路径，没有作完整许可证适用性认证；由DS2/DS5按最终产物绑定。最终Android13工具、真机链接执行、启动成本仍待DS6，WSL约1.94秒不是Android数据。

## 3. DS3：发送门与验收会假绿（P1）

**FACT**：两次layout失败后沿用旧JSON，随后focus成功覆盖last_command，原gate允许发送；B脚本large仍运行/零FINAL却exit0/PASS，A终稿未找到也能PASS，取消零图也未失败。root独立执行原脚本逻辑反例，无设备输入。来源：DS3-SCRIPT-PROBES.json、DS3-script-probes.py。

**FACT**：工具卡文本实际在content-desc，原snapshot只收text；model只从空态“引擎就绪”推断；终稿找FINAL large而真实是C1 final large；error用例真实B失败却要求三FINAL；聊天选择器同时匹配会话/聊天；截图尺寸硬编码手机，上翻对照又先回底部，改变原条件。来源：DS3-DS4-REVIEW.md逐项file:line和原fixture/UI JSON。

**INFERENCE**：需要重做这套验收脚本的关联与失败判据；没有产品红例时仍不改App，也不能用脚本假绿关闭四行。返工先做无设备负例，再交DS6。

## 4. 本轮已直接处理的小问题

**FACT**：独立小补丁small-fix/static-capabilities.patch只改engine_page.dart两行：web默认RPC无活动组件、结果见工具卡；subagents状态/结果从运行目录读取。补丁在C3→C4聚合的隔离源码check/apply0、后像字节一致；pub锁解析0、dart analyze0/No issues found。原项目runner日志自然写出63/63，未留失败标记；外层session在续做后不可查询，退出码未持久化，故该退出码为UNKNOWN，不补造0。来源：small-fix/VERIFICATION.json、FINAL-CHECKS.json、analyze.log、logic.log。

**FACT**：产品后像SHA256为1776d012e2e5acbfdfa46b917b35c40aed5790a136bed42200de32da127ef9bd。设备像素、正式/恢复包均未做，DS5/DS6最终字节重跑后再判。

**FACT**：DS4两份文档的计数/因果/接受状态/打包说明已生成corrected-docs/DS4/{REPORT.md,MERGE-BOUNDARIES.md}及文档patch，check/apply0，原DS4文件未改。六包新增24/42、宿主合计34/44；终止原因只保留推断；pi.tgz以真实schema14为基，powerline按独立npm资源/实际消费路径更新，不能拿W3旧引擎覆盖schema修复，也不能把fixed-npm整包覆盖用户目录。

## 5. 清单和测试口径

**FACT**：首次双读共1875个清单成员：DS1=76、DS2=628、DS3=1074、DS4=97。DS3只有checks/SHA256-VERIFY.json在两次读中不符；DS4还有checks/P11-delivery-verify.json未入清单。不能沿用“全部双读一致”或简单覆盖原清单；返工版保留原记录后重冻。

**FACT**：DS1的64/64来自自制4-worker并行runner，不能写成原tools/run-logic-tests.ps1已通过；报告后像7/文件53及冷启动样本口径还需纠正。DS2、DS3的Windows61/63和Linux两文件局部通过分别保留，不拼成Windows全绿。DS4后续原runner63/63属于其冻结源，不给最终合并包背书。

**FACT**：审查导入曾额外生成DS2四个pyc，已仅删除本轮新增缓存并复读；原清单文件未改。DS3原有两个pyc保持原哈希。来源：IMPORT-CACHE-CLEANUP.json和最终交付复核。没有设备、真实凭证、OAuth或计费操作。

## 6. 可直接派发的下一步

1. 把RETURN-DS1.md整份发原DeepSeek DS1：只修R1/R2及错误测试/复跑入口，交新DS1-R1。
2. 把RETURN-DS2.md整份发原DeepSeek DS2：恢复真实入口、校验/清理/新旧运行隔离、错误语义及设备脚本，交新DS2-R1。
3. 把RETURN-DS3.md整份发原DeepSeek DS3：发送门和A/B判据返工，先交无设备负例，交新DS3-R1。
4. DS4无需重复十步功能实验；采用本目录勘误副本并在下一冻结版补齐清单。小文案patch由DS5在接受基线上合入。
5. DS5可继续输入账/环境准备；在新审查前不得把当前共同锁、恢复或设备脚本列accepted。按GATE-DS5-DS6.json执行。
6. DS6暂不执行旧DS2/DS3脚本；新脚本审核通过且最终候选身份冻结后，仍先手机后平板。

**UNKNOWN**：最终合并、APK、恢复、两设备与原134行其余条件都没有因本轮审查自动关闭；用新的真实结果逐项更新，原owner/编号保留。

## 直接复制的返工提示词与补丁

- [DS1-R1：共同锁退路与helper失败退出](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/RETURN-DS1.md)，DeepSeek思考开启，支持时max。
- [DS2-R1：真实恢复与设备脚本门禁](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/RETURN-DS2.md)，DeepSeek思考开启，支持时max。
- [DS3-R1：失败后零发送及真实终态判据](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/RETURN-DS3.md)，DeepSeek思考开启，支持时max。
- [两行App文案补丁](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/small-fix/static-capabilities.patch)；[DS4修正版合并说明](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/corrected-docs/DS4/MERGE-BOUNDARIES.md)。
- [DS5/DS6当前接收门](F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/deepseek-review-2026-11-05/GATE-DS5-DS6.json)。

**FACT｜清理限制**：本轮清理脚本在执行删除之前被PowerShell数字签名策略拒绝（SecurityError/UnauthorizedAccess，非自动审批的blocked by policy）；5个新审查临时根保留于OWNED-TEMPS.json。未修改执行策略，未换方式或委托他人重试删除，旧拒删根未动。原始输出原因记录CLEANUP.json；正式App/设备没有操作。

