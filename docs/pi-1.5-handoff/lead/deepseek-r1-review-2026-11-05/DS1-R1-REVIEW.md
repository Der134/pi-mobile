# DS1-R1 共同锁返工独立审查

**FACT｜结论**：原helper依赖故障与抢锁拒绝的归档绿例可以保留其局部范围，但R1新增EngineAssetsNotInstalledException退路仍可在真实pi持锁时无锁写入并丢更新。当前不能把“无新的裸写退路”或“三写者共同锁完成”列为已关闭。此审查未修改原交付或产品，未操作设备/真实配置/计费。

## P1：版本不匹配也被当“从未安装”，外部旧写者未被排除

**FACT**：files/app/lib/engine_setup.dart:50–54把异常命名为EngineAssetsNotInstalledException；piCli在99–103中对以下条件都抛同一异常：manifest读失败/want或piVersion为空、isBundleInstalled为false（含版本不匹配、缺失/不完整/校验失败）。它不能表达“该support从未有能运行的pi”。

**FACT**：files/app/lib/engine_service.dart:1556–1559保留该类型，settingsTransaction:1593–1594捕获后走_preInstallSettingsWrite；1602–1614只看本实例_current/_stopping/_spawns/_orphans/cliRunning/restartTimer，随后直接ConfigStore.readText+atomicWrite。它没有参与proper-lockfile，也没有证明外部旧pi/子进程未在持锁。新版异常分类只改变退路入口，未排除上轮互斥反例本质。

## 本轮真实有界红例

**FACT**：DS1-R1-EXCEPTION-TEST.dart调用的是实际归档EngineSetup.piCli与实际EngineService.settingsTransaction，没有用FakeStartup直接抛类型异常。受控path_provider/native目录与APK manifest是明确假平台边界；pihome/settings是新系统TEMP内自产JSON，旧pi为W3原归档实际FileSettingsStorage。没有启动任何手机/平板或真实模型。

**FACT**：初始合成旧安装状态通过实际EngineAssetTransaction.isBundleInstalled(support,13,...)判true；所需pi来自W3完整代码树，npm只复制该安装判定所需三条真实entry。测试marker按该真实谓词所需字段构造，不冒称完整真实APK安装/完整npm运行。rootBundle只声明APK想要asset14，公开piCli因版本不匹配实际抛EngineAssetsNotInstalledException。旧pi实际模块仍可使用同一settings并持锁。

**FACT**：外部实际pi FileSettingsStorage在读到sentinel后持锁3.5秒；App settingsTransaction未报错，锁仍存在时文件变为含appProbe=1；pi提交后文件只剩sentinel与realPiWriter，appProbe消失。产品期望“锁内不裸写”的原assert失败，Flutter test exit1。原始结果：
- validOldBundleBefore=true，oldVersion=13，apkWantsVersion=14；
- actualPiCliException=“引擎资产版本不匹配或不完整，请重新安装引擎资产”；
- saveError=null，lockStillExists=true；
- before={"sentinel":42}；
- duringLock={"sentinel":42,"appProbe":1}；
- afterPiCommit={"sentinel":42,"realPiWriter":1}；
- oldPiExit=0，unlockedWriteObserved=true，appFieldLost=true。

来源：DS1-R1-EXCEPTION-PROOF.json、DS1-R1-EXCEPTION.stdout/stderr、DS1-R1-EXCEPTION-COMMAND.json；测试源码DS1-R1-EXCEPTION-TEST.dart。复制的新候选仅放原C3源码及DS1-R1五个产品后像，未修改这些产品文件。

**FACT**：首轮准备只复制package_config而缺package_graph，Flutter在运行测试前拒绝，保留DS1-R1-HARNESS-FIRST-*；补做offline/enforce-lockfile pub get后才得到以上真实红例。该准备失败不计产品故障。新TEMP为DS1-R1-EXCEPTION-COMMAND.json.root，按parent要求保留供复核，不触旧拒删根。

## 原R1/R2修复可保留的局部范围

**FACT**：原allowIdleFallback和_settingsIdleNoWriter已删除；普通helper/锁错误不再由catch-all落回裸写，Node输入/锁/temp移入同一try/finally，拿锁失败会关闭输入。原两个leader测试归档红/绿日志存在，helper预算也给出了真实锁状态与退出时序。上述代码与记录支持“已修原路径”，但不能覆盖新异常退路。

**UNKNOWN**：本审查没有重跑整套64 logic/99 runtime或Android，也没有确认新退路的自然发生频率；局部已修路径不因此撤回，但不得以总通过数否定本轮独立红例。

## 必须返工的准确条件

1. 重新区分“全新无任何运行资产”与“已有资产但版本不符/不完整/manifest失败”。不可把后者作为无第二写者的证明；已存在旧运行资源时，配置写入必须仍参加共同互斥或明确失败并保留字节。
2. 安装前配置保存能力仍保留，但不得仅靠本实例无进程证明跨进程安全；如果采用例外，需证明无其他可用写者，并覆盖旧runtime仍在但目标manifest变化的情况。
3. 加入本轮版本不匹配红例，以及坏manifest/缺marker/不完整bundle且外部真实holder存在的各路径；断言持锁期间原字节不变、不可静默成功，锁释放后恢复可保留两方字段。
4. 原helper依赖失败与锁预算/清理预算、安装前正常保存、三写者交错、原项目完整runner继续保留；不能删除本轮测试或换成只测异常类型。
5. DS5必须和DS2-R1的EngineSetup/piCli改动逐块合并；DS1引入的异常类型不得被最终合并误删或扩大含义。当前不应写为最终accepted；最终设备仍归DS6。

**INFERENCE**：需要DS1再修事务分类和例外不变量，超出文案/两行小bug范围。建议parent将本红例作为下一轮明确拒收门，而非继续以“安装未就绪则必无writer”的注释作为论据。

