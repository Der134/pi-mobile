# 本轮独立宿主验证及最新C3绑定

**FACT**：本轮在自建系统TEMP独占根安全解包原C3-R4 `final/candidate-source.zip`，实际SHA256为 `d0080c440087f945bf3687206f2f11f8a69ef9a4442da068cea18dfc6b17159e`。600项源码与C3原清单逐项相同，manifest为assetVersion 13 / piVersion 1.5.0。来源：INPUT.json、INPUT-FROZEN-VERIFICATION.json、SOURCE-BEFORE.json。

**FACT**：在既有PUB_CACHE使用 `flutter pub get --offline --enforce-lockfile`，退出0；原pubspec.lock SHA256为 `fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54`，解析后及最终恢复的字节相同，没有添加依赖。来源：COMMANDS.json、LOCK-CHECK.json、pub-get-offline.stdout.txt。

**FACT**：本轮亲自执行 `dart analyze`，退出0、No issues found；`tools/run-logic-tests.ps1`退出0、63/63全部通过，750.534秒；既有 `settings_manager_host.dart`、`data_safety_test.dart`、`extension_ui_host_test.dart` 共23项通过，退出0、41.378秒。每条命令、cwd、退出码、耗时及原始stdout/stderr均在COMMANDS.json与同名前缀日志。没有用C3历史检查替代本轮执行，没有新增产品测试。

**FACT**：原600项源码前后逐字节一致，SOURCE-DRIFT.json为空。实际Flutter加载原SettingsManager与ConfigStore，使用新建假配置分别跑plain/BOM两组，每组32次写入/复读快照；baseUrl写入及删除、headers/models/其他字段和其他provider保留、只读项目哨兵未变，均由原测试及归档复读得到。来源：SOURCE-AFTER.json、PROVIDER-WRITEBACK.json、settings-host-synthetic-evidence.zip、SYNTHETIC-EVIDENCE-SHA256.json。凭证均为原测试本轮生成的FAKE值，未访问用户auth。

**FACT**：假配置原始证据已归档并核验zip及每项SHA；仅删除经绝对路径及前缀确认的本轮独占TEMP根，清理前1155个文件，清理后根不存在。未操作设备、未构建、未修改共享产品、未触碰旧审批拒绝目录、未提交git。来源：CLEANUP.json与run_checks.py。

**FACT**：收尾只读比较最新 `final-v2/candidate-source.zip`，SHA256为 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`，匹配其frozen记录。新旧均600项，仅 `app/lib/chat_reducer.dart`、`app/test/runtime/c3_abort_wiring_test.dart` 两文件不同。consumer-audit/SOURCE-VERIFY所列11项消费者源码和25项engine资产全部逐字节相同；最新APK的25项engine资产也逐字节匹配最新源，APK SHA256为 `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`，匹配apk-binding且zip完整。来源：LATEST-V2-BINDING.json与其指向的原始快照、CHANGED.diff。

**INFERENCE**：配置和schema消费者核验可以按这11项源码及25项资产映射到v2；本轮完整analyze/logic/runtime的执行基线仍是旧d008源，不能称为新9cba完整源码重跑。新chat_reducer行为不由本轮23项宿主测试保证；实际页面、外部编辑器和设备结果也不能由这些宿主检查替代。推导依据为逐文件映射及两个实际差异文件；若后续交付改变消费者/资产或该行为依赖新reducer，应重新评估相应入口。

**UNKNOWN**：本轮读取C3自身v2检查时，其analyze已有退出0，完整logic/runtime尚无结束记录。缺其最后命令退出记录、原始日志结尾与source-after漂移结果才能判定C3自己的v2完整检查；保留的快照时间与逐字节SHA见LATEST-V2-BINDING.json。它们属于C3独立来源，不计入本轮执行次数。后续可用下列只读绑定脚本刷新观察，不能把刷新当重新执行测试。

1. 重跑本轮旧基线检查：`python docs/pi-1.5-handoff/C4-R1/checks/run_checks.py`。脚本验证d008固定输入、创建独占系统TEMP、离线解析、执行既有检查、归档假配置后验证范围并清理。
2. 只读核对最新v2绑定和C3原检查：`python docs/pi-1.5-handoff/C4-R1/checks/bind_latest.py`。新观察写入带时间戳子目录，原观察保留；不运行产品测试、设备或构建。

**INFERENCE（复盘）**：长检查期间交付会更新，收尾须逐文件重绑并明确实际执行基线；既有回源、哈希及不混淆消费者规则足够，本子任务无需新增AGENTS规则。
