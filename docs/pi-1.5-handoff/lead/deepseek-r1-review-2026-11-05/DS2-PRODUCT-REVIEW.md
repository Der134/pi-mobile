# DS2-R1 产品恢复路径独立审查

**FACT**：本审查只读DS2-R1产品/测试/日志，未修改原交付或产品，未操作设备、未访问真实配置、未跑重资产全套；未新建临时目录或做新的恢复实验。12个POST-IMAGES逐项SHA256均匹配，实际6项与DS2相同、6项changed/new；不是REPORT §2写的“8相同/4改”。

## 已修前一轮缺口的范围

**FACT**：LensAssets.reset已存在并由EngineSetup.resetEngineAssets调用；它通过forceResetEntries隔离name/binName及old/staging前缀，不直接删除这些条目。源：product/app/lib/lens_assets.dart:46–52；engine_setup.dart:219–229；engine_asset_transaction.dart:328–376。

**FACT**：UI将crashed纳入重置可达状态，并在crashed时先await service.stop再调用EngineSetup.resetEngineAssets；不是仅修改报错文本。源：product/app/lib/ui/engine_page.dart:50–64、350–378、731–747、1460–1475。

**FACT**：同进程LensAssets.ensure/reset采用静态support-path串行队列，失败tail转成已处理future，不永久污染后续队列；reset等待先前ensure。实现保留既有完整性校验、native链接及pihome用户状态边界。源：lens_assets.dart:28–52、94–108、137–159。

**FACT**：归档Linux测试从旧两old+无dest仍拒绝，继而assets.reset整体隔离、ensure重装，断言marker/filecount与canary；并用GatedInstaller验证同support并发ensure仅安装一次、reset等待且在用stage仍在。原日志已记录这些PASS，但本审查没有将其冒称新的独立实跑。源：product/app/test/asset/lens_reset_recovery_test.dart:202–235、242–308；checks/linux-r1-reset.log。

## 应纠正的小问题和证据范围

### P2/P3：错误栈没有按报告保留

**FACT**：engine_setup.dart:54–66的_prepareLens用catch(e)再throw StateError，只有原错误字符串，没有捕获/重抛原stack。报告“保留原错误链”不能推出保留原堆栈。parent已接手以catch(e,stack)+Error.throwWithStackTrace做独立小修；本审查不另改产品。

### P2：完整公开组合的quarantine保留范围尚缺测试

**FACT**：公开EngineSetup.resetEngineAssets的顺序是forceResetBundle → LensAssets.reset → extractPi(force:true) → retainLatestAssetQuarantine。前两个调用各自创建一份asset-quarantine；retainLatestAssetQuarantine在原asset_quarantine.dart中只保留时间最新的一份，删除其他份。故代码顺序会令较新的lens隔离成为唯一保留者，旧pi/npm隔离不再作为同一重置操作的完整回退材料保留。源：engine_setup.dart:219–229；engine_asset_transaction.dart:338–376；固定C3源app/lib/asset_quarantine.dart:4–28。

**INFERENCE**：若产品要求保留“整次重置的上一组引擎+扩展资产”，当前分两份quarantine再只留一份不满足该语义；如果只要求重装引擎成功后保留最新组件，则该行为可能被接受。这是需要准确描述/补公开组合测试的保留范围问题，不能在无新实跑的情况下冒称已发生用户数据丢失或直接提升为P1阻塞。

**FACT**：70+断言测试直接调用LensAssets.reset，而不执行EngineSetup.resetEngineAssets/EngineViewModel.resetAssets，所以没有验证上面的双quarantine留存、rootBundle真实加载或UI崩溃态完整流程。4启动专项也override了startupIo.ensureLens，不是实际EngineSetup._prepareLens路径。不能写“全条公开组合经真实调用完成”。源：lens_reset_recovery_test.dart所有assets.reset调用；lens_startup_test.dart:10–20。

**UNKNOWN**：最终组合中引擎初始化/一次性CLI与EngineSetup.resetEngineAssets交错的实际行为、Android native链接/13工具、真实页面与恢复/隔离保留策略，仍需DS5/DS6同一最终字节验证。LensAssets级别串行测试不能单独关闭全部公开入口并发。

## 合入建议

**INFERENCE**：相比原DS2，恢复功能现在有真实实现和局部Linux证据，可以进入DS5隔离组合审查；是否正式接受需parent结合设备脚本审查、错误栈小修和最终组合检查决定，不能由本文件批准整包或设备通过。

1. parent处理两行栈保留小修，并用实际EngineSetup.ensureLens入口的path_provider/rootBundle假平台测试证明保留原栈。
2. 修报告POST-IMAGES计数为12匹配、6旧同/6changed/new，区分产品4改与测试2改/新增。
3. 给公开reset组合增加一例最终quarantine内容断言，先明确保留范围；不要仅扩大底层70断言计数。
4. DS5合入后自然跑原完整runner；Windows61/63与Linux两文件分开，原route/product测试与最终设备结果不可串接成全通过。

**FACT**：实际path_provider最小mock可复用现有pipocket/app/test/runtime/data_safety_test.dart:63–67的PathProviderPlatform.instance替换及tearDown恢复，无需新增库；实际rootBundle可在Flutter测试用binary messenger的flutter/assets handler仅提供受控假资产。该建议不是已执行的新测试结果。

