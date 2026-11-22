from pathlib import Path
import hashlib
import json

out = Path(__file__).resolve().parent
project = out.parents[3]
base = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/'
here = base + 'lead/deepseek-r1-review-2026-11-05/'
common_path = project / 'docs/pi-1.5-handoff/deepseek-dispatch-2026-11-05/COMMON.md'
common = common_path.read_text(encoding='utf8')

def write(name, text):
    (out / name).write_text(text.strip() + '\n', encoding='utf8')

write('RETURN-DS1-R2.md', f'''
# DS1-R2｜共同 settings 写入退路再修

你是 DS1-R2，沿用用户指定的 DeepSeek v4.1 flash 1017 执行会话。开启思考；若界面提供思考强度，选最高可选档。这是任务复杂度安排，不声称该模型的可用档位或能力已验证。不要再派生 worker。

**FACT｜验收决定**：DS1-R1 原两个红例的修复保留；新发现版本不匹配时仍会无锁写入并丢字段，DS1 尚未关闭。你的工作是修这个实际反例，不是重建一轮基线报告或重写整个配置系统。

## 必读输入与基线

1. 项目 AGENTS/PROJECT/TODO，改 lib 前读 MEMORY 架构约定。
2. {base}deepseek-workers/DS1-R1/REPORT.md、DESIGN-R1.md、OPEN-ITEMS.json、INPUTS.json、WRITERS.json、SHA256.json。
3. {here}DS1-R1-REVIEW.md、DS1-R1-EXCEPTION-TEST.dart、DS1-R1-EXCEPTION-PROOF.json、DS1-R1-EXCEPTION-COMMAND.json、DS1-R1-EXECUTED-PRODUCT-HASHES.json、ds1-r1-exception-repro.py、rerun-ds1-r1-exception.py。脚本含历史TEMP与输出路径，先读、复制并改成你自己的路径，不能直接运行覆盖本交付。
4. C3-R4 final-v2 candidate-source.zip，SHA256=9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c；DS1-R1 SHA256.json 自身=ea454bf065c291299fccb3fc0560f8dfc14c870f98cc724d7d617112a54914bc。
5. 从新TEMP解出上述C3基线，check→apply DS1-R1 cumulative产品与测试补丁，不重复叠DS1原稿。产品补丁SHA256=0c9b90990428dfe1f03be17964a37b9f5c8d8a1c47d4ec4820260c29c0a375fc；测试补丁SHA256=be1801972d96b1454c3b535fd77dddd9a6af5a6c48d7636b61e19a3671fb8379。先核原清单再应用，核后像。powerline沿用R1原固定前后像，不擅自升级。

## 缺陷与不可改变的判据

**FACT**：EngineSetup.piCli 对从未安装、已有资产版本不匹配、不完整与manifest失败使用同一 EngineAssetsNotInstalledException。EngineService 捕获后只凭本实例无进程便 _preInstallSettingsWrite，未排除旧外部pi writer。

**FACT**：leader用实际piCli+settingsTransaction、真实旧pi FileSettingsStorage，在旧asset13有效且APK想要14的受控样本上得到：锁仍在、saveError=null、App先写appProbe=1、旧pi提交后appProbe消失。path/native/manifest是明确假平台；旧安装只满足实际安装谓词，不冒充完整旧APK。测试应拒绝无锁写，实际exit1。不得改assert或把测试改为直接抛异常的FakeStartup。

## 逐步执行与验证

1. 记录新TEMP所有权、双仓开工状态、必要输入完整哈希。先确认Node/Dart/Flutter和离线依赖可用。
   验证：清单逐项匹配，后像与固定R1一致，未写共享仓。
2. 在自己副本复现上述异常分类红例。准备工作失败与实际产品失败分开；flag/lock每次使用新目录，防旧flag造成假时序。
   验证：真实holder实际存活且锁存在时观测原字节；用实际入口触发版本不匹配；保存命令、退出码、原始输出与JSON。
3. 做最小事务分类/互斥修复。已有运行资产但版本不符、损坏或读取manifest失败，不能作为“无第二写者”的证明；这些情况下须参加同一共同锁，或明确失败且不动字节。不要新建catch-all退路，不要仅重命名异常/检查本实例idle。安装前保存继续支持，但其跨进程安全条件须可证明；无法证明时不能静默裸写。保持EngineService/SettingsManager现有职责，不新增第三方库。
   验证：原红例原判据转绿；锁内原字节不变，失败不假报running；锁释放后的恢复保存保留双方字段。
4. 用同一真实入口扩展已有资产+坏manifest、缺marker、不完整bundle的holder反例，并保留真正全新安装前保存正例。每例单独有新目录、真实holder与时序，不能拿异常类型测试替代互斥合同。
   验证：任何允许裸写的路径都有可复核的无并发writer论据；上述持锁路径均不裸写、不释放别人锁、不丢字段。
5. 重跑R1原两个leader repro（原文件逐字节保留）、helper锁预算/收尾预算、三写者交错与15场景harness；完整原logic runner及受影响runtime，dart analyze必须No issues found。测试缝不进入生产默认分支。
   验证：记录真实exit、时长、总数；外部C3_ABORT_TRACE缺失仍列UNKNOWN，不计通过；若环境失败重复两次就交精确阻塞，勿再只重建基线。
6. 对照DS2-R1及leader小修的EngineSetup改动，写DS5逐块合并说明，不在自己副本叠未接受的DS2-R2产品。_ensurePiHome首启/迁移写者、其他配置多写者和UI错误可见性仍按原owner登记，不偷偷宣布关闭。
   验证：明确异常分类、共同锁与lens栈修复的接口；不丢DS2恢复入口、不误回资产13覆盖schema14。
7. 交付 {base}deepseek-workers/DS1-R2/，产品/测试分开，推荐同时给R1增量与C3 cumulative，标明每个精确前置SHA；归档新反例与原两例文件哈希。
   验证：check/apply+逐字节后像；SHA256.json双读全匹配；共享App状态不变；归档后只清自己本轮TEMP，旧拒删根不碰。

## 明确拒收条件

任何版本/完整性失败路径仍能在真实外部pi持锁时写入；通过改expected、假holder、只读进程内状态或缩短holder使反例消失；把Windows结果写成Android通过；把安装前例外证明扩张到迁移/坏资产；缺实际完整runner退出码。任一成立都不得自称关闭。

## 最终回复

只写结论、红→绿依据、未关闭项和交付路径。你不自行接受自己的交付；DS5/DS6继续等leader复核。设备操作全部禁止。

---
{common}
''')

write('RETURN-DS2-R2.md', f'''
# DS2-R2｜修实际 App 设备脚本链路，补公开恢复组合证据

你是 DS2-R2，沿用用户指定 DeepSeek v4.1 flash 1017。开启思考，有强度档则选最高可选档；不要派生worker。只在新系统TEMP工作，不碰设备。目标是让真实主入口和夹具/校验器合同一致，不重复Rust编译、许可证搜集或全部重资产测试来稀释缺陷。

**FACT｜决定**：R1产品已经接入lens重置与崩溃态入口，可作DS5隔离组合输入；设备脚本仍拒收。本轮5个无设备拒收见证和静态入口错误见 {here}DS2-SCRIPTS-REVIEW.md、DS2-R1-SCRIPT-PROOFS.json、ds2-r1-script-proofs.py。产品证据范围见DS2-PRODUCT-REVIEW.md。

## 输入和基线

- {base}deepseek-workers/DS2-R1/ 整包，SHA256.json自身=5d6c444b42997c67a225e2c93f219a84e836a3536618ee0b8f6561ab7dfa966b；64项已由leader独立双读匹配，仍须开工复核。
- C3 source SHA256=9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c；check→apply DS2-R1 patches/product-r1-vs-c3r4.patch 和 tests-r1-vs-c3r4.patch，不叠DS2原稿。
- {here}small-fixes/DS2-R1-small.patch、VERIFICATION.json、LENS-STACK-TEST.dart、STACK-red/green.json、ANALYZE.json。该窄补丁在R1产品后像上保留原栈；check→apply后engine_setup.dart SHA256应=7bacd3be6943cb7f1a19b2c42a41d788b8809e9c9aa2400907a8f087d6442ccc。不要撤销该小修。
- 原21负例独立通过仅说明其覆盖范围；它们没有调用新的ds6_app_runner主入口。不得把21/21当本轮验收。

## 工作顺序与每步判据

1. 写输入、所有权、工具预检与步骤。读实际common/app_runner/events/workspace/pid/fixture/main、测试和APP-WORKFLOW，而不是只读报告。
   验证：必要输入哈希、check/apply、12后像逐项匹配；纠正R1报告为6项旧同、6项改/新增，非8/4；Windows61/63与Linux补验分开。
2. 复制leader证明到自己的路径，保持原断言，先跑本轮5红例：正常prepare→capture runId不衔接；错误父进程+普通文本+不存在截图仍PASS；无ownership生成删除；真实fixture字段无法通过mark；fresh stage未定义。
   验证：0设备动作，破坏性命令只记入fake transport不执行；假数据明确标记，proof不是产品通过证据。
3. 修完整主入口生命周期。一个测试系列持久绑定同一prepare身份、nonce、设备/包/APK/fixture；各采集阶段可有独立ID但归属于同一系列。prepare/capture的verdict=None不能被setdefault留成None。capture读取本轮实际下载XML文件，核dump/pull的exit、新文件和内容；stdout摘要不能当XML。指导App选实际workspace子目录，fresh A/B/C各有真实部署/切换入口和相互独立运行身份。
   验证：调用实际main连续prepare→capture→verify→cleanup的无设备完整正控能按约定退出；中断、旧bundle、混设备、错nonce、错APK均阻断。
4. 统一App公开workspace与现有所有权保护。若保留/sdcard路径，必须readlink/真实路径包含关系、设备/包/本轮nonce及实际owner标记全部复读后才写或删；不能只比较字符串。固定扩展名已有文件不得覆盖；新建目录、扩展内容哈希、创建者和清理后空态须核。extensionPath不可由任意bundle直接rm。
   验证：无owner、错owner、符号链接逃逸、prefix sibling、伪bundle/扩展路径与预存同名文件均零破坏性调用；清理仅自己新建内容，不碰用户文件。不能通过把测试对象换回私有CLI绕开App路径。
5. 修验收证据。删除父进程门的恒真分支，核实际App进程/引擎身份、starttime和本轮RPC事件来源；UI工具名子串不是卡片，screenshots非空不是截图。校验实际卡、文件存在、PNG尺寸/摘要与本轮关系；截图后人工目视暂停再继续。fake provider和当前App模型每次发送前精确绑定，不能为证明产品而运行独立CLI填App行。
   验证：错误父进程/旧卡/纯文本/不存在或旧PNG/尺寸错误均不PASS；App通道和CLI通道分别列证据。
6. 统一fixture与verifier的真实数据形状。初始化并校验fresh stage；mark从真实tool_result/disposition以同一调用ID关联，不能往测试正控注入真实fixture没有的字段。blocking真实存在及被服务确认、defer字节不变、suppress插注释且fresh确认后不再报原诊断均分别有判据。
   验证：用真实fixture执行产出的事件建正控（必要时只mock明确外部API）；不要仅手工拼PASS JSON；A/B/C有独立run与统一series；失败/缺数据必须FAILED或UNKNOWN，不能仍PASS。
7. 设备canary改为自己可控样本的实际字节摘要，不能把路径数或列表摘要称内容不变。不要读取真实用户auth/settings/models/mcp内容来补证；实际用户保全只能由DS6在其授权边界执行。
   验证：同路径改内容的负例会被识别，安全样本前后字节一致正例通过。
8. 产品只补公开EngineSetup.resetEngineAssets实际组合测试。覆盖坏lens残留→reset→实际ensure与quarantine最终内容、pihome假canary和并发边界；先如实记录两份quarantine被retainLatest裁剪的范围。本轮不擅自扩张保留策略，也不把未实测结果叫数据丢失；若发现违反既定产品恢复合同，给最小补丁和证据再交leader。
   验证：不是只调用LensAssets.reset；保留leader原栈测试红绿、analyze及受影响实际入口。产品若再改，跑完整原logic/runtime；纯脚本改动不为凑数重跑重资产套件。
9. 在自己的复制交付运行公开PowerShell/Python入口并验证退出传播、路径可携、输出不写封存树。系统签名/审批拒绝时停止该调用，不改策略绕过；可另记录AST解析及被允许的直接Python测试，不能冒称wrapper实跑通过。
   验证：原21负例保留，新5见证原判据转绿，真正App main全阶段正控和所有安全负例通过；0真实ADB/设备动作。
10. 交付 {base}deepseek-workers/DS2-R2/，脚本/产品/测试分清补丁和后像；逐项记录仍待DS5/DS6的Android、13工具、截图和资源项。
   验证：清单双读、原交付和共享App不变、原行尾保留、只清自己本轮TEMP。别再只报负例总数。

## 拒收条件

App main未被测试；用CLI结果关闭App页；错误父进程或缺卡/PNG仍PASS；任何无owner清理；fixture/verifier靠测试专属字段凑绿；fresh仍只有文案步骤；将设备/许可证/全部13工具误记通过。你不批准自己的交付。

---
{common}
''')

write('RETURN-DS3-R2.md', f'''
# DS3-R2｜修运行身份、暂停恢复及当前会话绑定

你是DS3-R2，沿用用户指定 DeepSeek v4.1 flash 1017。思考开启；若平台提供强度档，选最高可选档。不要派生worker。职责是脚本可靠性；不操作设备、不改App产品、不宣称large或四行设备项已解决。

**FACT｜验收决定**：R1原旧layout/终态门改进可保留，但3项新无设备反例成立，尚不能给DS6执行。见 {here}DS3-SCRIPTS-REVIEW.md、DS3-STATE-PROOFS.json、ds3-state-proofs.py。必须修完整状态合同，不能仅改测试数据目录。

## 输入和已做小修

1. {base}deepseek-workers/DS3-R1/，SHA256.json自身=b351fba63d247acaf34c9e29dd23dbc41f2a22abbf85ccbbcf1351a7bfbdb584，496成员；原件保持封存只读。
2. {here}small-fixes/DS3-R1-small.patch、VERIFICATION.json、TIMESTAMP-RED-GREEN.json、WRAPPER-ENTRY-CHECK.json、WRAPPER-AST.json、WRAPPER-negatives-final.json、WRAPPER-module-green.json。
3. 在新TEMP复制R1的tools与fixtures等必要材料；从交付根check→apply leader窄补丁并核4后像。这些小修支持真实整数毫秒时间戳（保留ISO/拒bool）、随包fixture及abort文件名、wrapper模块搜索和封存输出保护。不得撤销。wrapper仅AST+对应Python模块动作验证，完整PS调用仍待允许的执行环境实跑，不能改称已通过。
4. leader温和小修后的负例18/18、归档9断言均通过，仍不覆盖下面3项。不要盲跑leader脚本，内有本轮TEMP和封存输出路径；复制改为自己的唯一输出。

## 逐步工作与验证

1. 核必要输入、读取actual Device/CaseRunner/StateStore/SessionProbe/CLI/transport和原18负例；记双仓基线与TEMP。
   验证：哈希匹配，原工具行为和小修后像确认；任何设备/付费调用不发生。
2. 复现leader三个红例。用原CaseA合法模拟完成再换serial/APK/tag复用state；在视觉暂停后模拟换已装APK再resume；可见provider=probe-other而所读session=配置faux。
   验证：原版分别出现零命令PASS、未重新核APK仍继续、provider不一致仍发送。只用fake transport记录，不实际点按或安装；不手写PASS状态代替合法首轮执行。
3. 明确运行身份并持久绑定case类型/variant/tag、serial/package、候选APK、配置/fixture与状态目录。新运行不得自动加载旧完成/失败state；--resume仅续同一尚未结束且身份相符的运行。不同身份必须在任何设备输入之前拒绝。不要只加“操作者换目录”说明。
   验证：已完成→新tag/设备/APK、CaseA/B或variant互换、配置/夹具改动、失败终态被重用均非PASS且零设备输入；同一未结束运行正常resume正控通过。
4. 跨进程/视觉暂停恢复重新核serial/package/当前已装候选身份；旧installed-apk.json不是当前证据。可设计有依据的安装身份缓存失效，不能只pm path存在。resume先核身份再force-stop/导航/发送。截图approval核文件实际摘要、所属run/phase；旧/改过/别设备截图不得批准。
   验证：暂停后换包、复制缓存到另一设备、错包、PNG被替换、旧approval/错phase均阻断且无输入；当前APK不变的恢复保留原先进度并继续实际后续断言，不重复发送。
5. 当前会话/分支必须有真实可审查的身份来源。可见provider精确等于期望，而非任意probe-前缀；不能以ls -t最新session证明当前聊天模型。绑定当前session及其活动分支模型/工具调用链，发送后bind_round仍读同一路径/分支，不能再随便取最新。若现有入口不能提供身份，本轮明确BLOCKED并交最小只读接口需求给leader，不能猜路径、改App架构或退回宽松门。
   验证：最新文件≠当前会话、可见probe不同、当前真实模型但最新文件faux、分支切换后旧model_change、发送期间其他session写入均阻断；同一当前faux会话同一分支正控能够绑定唯一新user及本轮toolCall。采用真实归档结构，禁止测试专属字段弥补产品无接口。
6. 精确解析mCurrentFocus的组件包名，不能字符串子串匹配（如目标包后缀/同前缀另包）。保存/恢复IME沿用纪律；系统BACK禁止。每次点击前新dump、进程自然exit0、新截图尺寸均保留。
   验证：包名前缀碰撞/锁屏/错尺寸/旧layout/未完成子进程均零输入；原18项负例不退化。此项按实际源代码补无设备确定性负例，不虚构真机表现。
7. 修公开CLI/wrapper的路径和退出行为，保持leader小修；显式区分全新运行与--resume，参数不允许被静默忽略。输出是自己新建路径，不回写原checks。完整入口正控实际跨进程（可用本机fake transport adapter）而非仅调用单个函数。
   验证：配置从约定根或绝对路径解析一致；wrapper允许时实跑，不允许时保留拒绝和AST/Python的准确范围；不改变策略绕过。
8. 重跑18负例、归档9断言、真实整数时间戳的bind_round和新增三组状态红绿。退出码0/PASS、FAILED、BLOCKED、PAUSED各有正确路径；无产品改动不重跑整套App重资产检查凑数。
   验证：旧样本、不同运行、未核当前会话或缺目视不会产生PASS；CLI结果与RESULT一致；0真实device/model/付费调用。
9. 交付 {base}deepseek-workers/DS3-R2/，包含R1+leader小修之上的增量补丁、必要完整后像/夹具、重跑入口、输入哈希、逐项开放条件、所有权与清理。
   验证：新目录可携执行，SHA256双读一致；原R1和共享App不变；只清自己本轮TEMP。你不关闭四行，也不接受自己的交付。

## 阻断门

任何旧state跨身份直接PASS；缓存APK替代当前身份；最新session冒充当前会话；UI/provider不符仍发送；修改expected或假造设备证据；目视approval只凭旧记录而不核实际截图。任一仍存在即保持未接受。

---
{common}
''')

write('small-fixes/README.md', '''
# leader 本轮小修

**FACT**：原DS1/DS2/DS3封存交付与共享pipocket均未改。下列是待合入的新窄补丁；VERIFICATION.json列逐文件完整前后SHA256，check/apply均0且后像逐字节相符。

| 补丁 | 前置 | 改动 | 已执行验证 |
|---|---|---|---|
| DS2-R1-small.patch | DS2-R1产品后像 | lens错误包装保留原堆栈，保留恢复提示 | 实际EngineSetup.ensureLens入口红exit1→绿exit0；dart analyze No issues found |
| DS3-R1-small.patch | DS3-R1交付根 | 整数时间戳、随包fixture、abort样本文件名、wrapper模块路径与封存输出保护 | 实际归档bind_round红→绿；18/18、0真实子进程设备调用；归档9断言；wrapper AST零错及相应Python模块动作通过 |

**FACT**：DS2实际入口测试源码为上级LENS-STACK-TEST.dart；输出STACK-red/green.*。DS3证据为TIMESTAMP-RED-GREEN.json、WRAPPER-ENTRY-CHECK.json、WRAPPER-negatives-final.json、WRAPPER-module-green.json、WRAPPER-AST.json。PowerShell wrapper本身没有执行，不冒称执行策略已解决。

**FACT**：wrapper的negatives/archived-probe现在要求-OutPath为封存目录外、未存在的绝对文件路径，父目录须先由调用者在自己的TEMP建立；相对Config仍按交付根解释，和原说明一致。恢复调用者工作目录和PYTHONPATH。只修原范围，不证明核心身份安全门已通过。

**UNKNOWN**：整套最终组合logic/runtime、设备与最终APK尚未重跑；DS1共同锁、DS2/DS3核心脚本问题仍按上级拒收门执行，不能仅据这些小修启动DS6。DS5合并DS1/DS2的engine_setup.dart时须逐块处理，禁止整文件互相覆盖。

**FACT**：生成脚本首次发现negatives.py无末尾换行而本轮编辑多加换行，导致首版组合diff格式失败；已恢复原末尾字节后重制补丁。此为leader制补丁错误，未归因worker；最终VERIFICATION.json记录成功check/apply与后像。
''')

gate = {
    'classification': 'FACT: leader decisions after local independent review; no device acceptance',
    'supersedes': 'lead/deepseek-review-2026-11-05/GATE-DS5-DS6.json for DS1/DS2/DS3 current submissions only; historical evidence retained',
    'DS1': {'status': 'HOLD_FOR_R2', 'reusable': 'R1 original helper/fallback-path red-green evidence remains local evidence', 'blocker': 'Actual piCli version-mismatch exception permits unlocked write while real old pi holder is active; app field lost', 'proof': 'DS1-R1-EXCEPTION-PROOF.json', 'prompt': 'RETURN-DS1-R2.md'},
    'DS2': {'product': 'CANDIDATE_FOR_ISOLATED_COMBINATION_ONLY', 'deviceScripts': 'REJECT_CURRENT_WAIT_R2', 'smallFix': 'small-fixes/DS2-R1-small.patch', 'proof': 'DS2-R1-SCRIPT-PROOFS.json', 'prompt': 'RETURN-DS2-R2.md', 'unknown': ['public reset full quarantine composition and concurrency', 'final native/license closure', 'Android 13 tools and resources']},
    'DS3': {'productPatch': 'NONE_DELIVERED', 'deviceScripts': 'REJECT_CURRENT_WAIT_R2', 'smallFix': 'small-fixes/DS3-R1-small.patch', 'proof': 'DS3-STATE-PROOFS.json', 'prompt': 'RETURN-DS3-R2.md', 'blockers': ['completed state reused across identity', 'resume trusts cached APK', 'visible provider and latest session can mismatch active chat']},
    'DS4': {'status': 'UNCHANGED_FROM_PRIOR_REVIEW; no new DS4 acceptance this round'},
    'DS5': {'allowed': 'Read-only preparation and isolated candidate conflict review including DS2 recovery and leader narrow patches', 'hold': 'No final freeze/release acceptance until DS1-R2 and relevant DS2/DS3 entry contracts reviewed', 'schema14PiTgzSha256': 'b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801', 'note': 'Keep actual engine schema14 + final npm deployment distinct; asset13 source is not final accepted runtime'},
    'DS6': {'currentDS2DS3Scripts': 'DO_NOT_EXECUTE', 'unblock': 'leader-approved R2 scripts plus DS5 frozen APK/assets/source identity', 'next': 'own one device, phone then tablet; real current identity and screenshot review required'},
    'modelAssignment': {'execution': 'user-named DeepSeek v4.1 flash 1017; thinking on / highest selectable level, no availability claim', 'leader': 'current chat independent audit and narrow fixes'},
}
write('GATE-DS5-DS6.json', json.dumps(gate, ensure_ascii=False, indent=2))

write('README.md', '''
# DS1-R1 / DS2-R1 / DS3-R1 leader 复审与下一轮派发

**FACT｜结论**：三组交付均有可继承的局部改进，但整体仍需返工；当前DS2/DS3脚本不能交DS6执行。原封存交付不改。本目录GATE-DS5-DS6.json取代上轮对应三组当前门状态，历史结论和原证据保留。

| 任务 | 已核实范围 | 本轮拒收依据 | 可直接派发 |
|---|---|---|---|
| DS1-R1 | 165清单成员匹配；原两条修复证据保留 | 实际piCli版本不匹配进入安装前退路，真实旧pi持锁时App仍裸写，字段随后丢失 | [DS1-R2](RETURN-DS1-R2.md) |
| DS2-R1 | 64成员/12后像匹配；恢复入口已实现；原21负例独立重跑通过 | 正常跨stage身份失败；错父进程/无卡/无PNG仍PASS；无owner清理；fixture字段不一致；fresh初始化失败 | [DS2-R2](RETURN-DS2-R2.md) |
| DS3-R1 | 496成员匹配；小修后18/18及归档9断言通过 | 旧完成状态跨设备/候选复用PASS；暂停恢复只信旧APK缓存；可见provider错配仍发送 | [DS3-R2](RETURN-DS3-R2.md) |

**FACT**：725项输入成员独立核验；本轮新反例均在本机隔离环境，未操作设备、未读取用户凭证、未发真实模型请求。DS1用了真实旧pi写者与实际产品入口，path/native/manifest边界明确模拟；DS2/DS3使用记录型假transport，证明脚本漏洞，不冒充设备结果。

**FACT**：已交付[5文件小修](small-fixes/README.md)：DS2保留原始错误栈；DS3修整数时间戳、随包样本及wrapper入口/输出保护。实际lens入口红→绿、analyze零问题；脚本模块动作18/18、归档9断言。PowerShell wrapper只解析和相应Python动作验证，未执行wrapper。

**FACT**：详细证据在[DS1](DS1-R1-REVIEW.md)、[DS2产品](DS2-PRODUCT-REVIEW.md)、[DS2脚本](DS2-SCRIPTS-REVIEW.md)、[DS3脚本](DS3-SCRIPTS-REVIEW.md)。所有原始输出、源码、前后像和完整SHA随本目录交付；最终复核见FINAL-VERIFICATION.json及SHA256.json。

**INFERENCE｜分工**：三份R2提示词可并行交给用户指定DeepSeek，思考开启、有强度档则最高可选；DS1只修共同锁退路，DS2修App主入口/恢复组合，DS3修状态与会话绑定。基于各组复现证据安排工作，不以模型名称担保完成。三组交付后由本leader复审。

**FACT｜DS5/DS6门**：DS5可继续隔离组合和冲突审查，不得接受共同锁完成或冻结发布；DS6等待审核通过的R2入口与同一最终APK。DS1/DS2共同修改EngineSetup，须逐块合并；最终继续用schema九项修复资产14，不能被C3源码资产13覆盖。前一期未关闭条件、真实手机/平板、外部授权和完整配置多写者不随本轮改变。

**UNKNOWN**：最终组合套件、设备/资源与公开reset的完整隔离保留范围尚缺实证，分别由DS5/DS6和DS2-R2补；不以本机小修关闭。已有拒删/签名策略阻止的旧TEMP保持原状，本轮清理详情见CLEANUP.json；所有证据已固化，不靠TEMP链接交付。

**FACT｜复盘**：本轮未新增AGENTS永久规则；现有回源、实际入口、每步身份、无证据不通过及保留行尾规则已覆盖所遇错误。可复用教训：负例应触及公开主入口；运行身份要跨暂停持久核验；异常名不能代替互斥不变量；原文件没有末尾换行时制补丁也需保留。
''')

write('DISPATCH.md', '''
# 下一轮派发顺序

**FACT**：下列每份提示词都包含共同纪律、基线、逐步判据、交付和拒收条件，可单独复制给对应DeepSeek会话，不用另拼COMMON。

1. DS1会话：完整粘贴RETURN-DS1-R2.md；只接共同settings事务退路。
2. DS2会话：完整粘贴RETURN-DS2-R2.md；接App脚本全链路及公开恢复组合。
3. DS3会话：完整粘贴RETURN-DS3-R2.md；接跨运行身份、恢复和当前会话。

**INFERENCE**：三组输入独立，可并行做。沿用用户指定DeepSeek v4.1 flash 1017，思考开启；有强度档选最高可选。这里不确认具体服务当前提供何种档位。

**FACT**：DS5继续只读准备/隔离审查；DS6暂停使用当前DS2/DS3脚本。三组R2回交后由当前leader审核，小问题直接修；各worker不得自批、互相覆盖或操作设备。
''')
print(json.dumps({'written': ['RETURN-DS1-R2.md', 'RETURN-DS2-R2.md', 'RETURN-DS3-R2.md', 'README.md', 'DISPATCH.md', 'GATE-DS5-DS6.json', 'small-fixes/README.md'], 'commonSha256': hashlib.sha256(common_path.read_bytes()).hexdigest()}))
