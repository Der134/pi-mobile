# C1-R3 → C3

**FACT**：C1仍未关闭。本包为局部产品候选。基线：共享pipocket HEAD7182ed947b97aba909dd39858d0ac0455b53262f跟踪内容→W3文本+candidatepi→W4v2→lead stable（禁止再叠dialog-route）→C1v1→leader guard→R2产品/测试；每步check/apply，manifest13/1.5.0。所有输入hash见INPUTS/VERSIONS。

|FACT补丁|完整SHA256|
|---|---|
|C1v1前置|e8bacb4737f27c4c831cf5f5a8361dda6a90ccf95fc0f38cb0f29c2c49c8cfe1|
|leader guard|3585dae7b3088362d5e45c133d7bf1779dfe1b752e629538deb02f175163d0ec|
|R2产品delta|60da8e418618a90ae08aa9e1fecef46acaf1d6e512b695519c8d199cdd01c6aa|
|R2测试|b9742a5c877875e51ad5f2c192e54e25654556ff2238f920323d83c0a096e7f7|
|W3 pi.tgz|65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c|
|W4v2|ca4bd7757538cc703e4fe20c6f04582f612a0cd5b47909a8b536b3efecc09282|

**FACT**：C3-R2 status-tests.patch SHA256=ac25f7f9d82c3e93d28419ab2e54363d4e0096fc48d4d20a71f739cfd1e4c522，改async_runs及084测试，与C1无重叠；独立及最终R2组合check/apply有日志。主63文件套件不含C3补丁。**UNKNOWN**：最终组合APK/套件验收归C3。

**FACT**：C1不改EngineService。C3需观测pending关联、每id恰好一次完成、停止重启清空、旧代末帧不能改新代；CLI pending map=0不能替代App观测。最终源码/依赖/资产/APK与设备包名/截图尺寸须对应。

启动本地Node夹具，无新增库：

```powershell
$env:C1_R2_LOG = Join-Path ([IO.Path]::GetTempPath()) ('probe-c1-r2-sse-' + [guid]::NewGuid().ToString('N'))
node 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R3/c3/faux-server.mjs'
```

**FACT**：只监听127.0.0.1:18765，拒绝复用证据目录；保存完整请求体/SSE，不记认证头。C3对获准设备单独转发该端口，把c3/models.fixture.json经隔离配置入口合入新provider，选择probe-c1-r2/c1-r2，关闭compaction/retry。扩展c3/extension.ts放入独立agent/extensions/probe-c1-r2.ts，子进程环境C1_MULTI_IMAGE指向c3/image.png的设备隔离副本；后台独立引擎也须加载provider/extension。不覆盖用户配置。

|输入|C3验收断言|
|---|---|
|FACT C1_R2 success|三同名不同ID卡、交错三次partial；每id一卡/一图，FINAL-A/B/C替换部分文字，耗时存在、partial/running清理|
|FACT C1_R2 error|B抛错，实时保留最近partial文字/图；A/C终稿各归本卡，不串卡/重复图片|
|FACT C1_R2 abort 后App停止|先截图部分内容再停止；最近partial图文/耗时/中止标记保留，pending清0；随后success成功|
|FACT C1_R2 large|A的blob512000 bytes真实增量SSE；参数完整、界面可操作、终态清理|
|FACT C1_R2 interrupt 后success|故意截断流；prefix与错误可见，pending清0，无持续运行；下一请求成功|
|UNKNOWN 停止重启/旧代末帧/逆序终态|记录EngineService代际/id完成次数；交换捕获末帧仅兼容性夹具，不称自然顺序|
|UNKNOWN 图片专项|App6MiB上限、文字/视觉提示、单条回显、输出/放大像素可见|

**FACT**：夹具真实CLI自检c3-fixture-selftest及c3-fixture-large-interrupt退出0，包含断流后新请求；请求/响应/会话原始记录归档。交接文字不关闭设备UNKNOWN。

**FACT**：history-r2重启回读没有恢复本轮partial文字；修复仅当前实时界面，不承诺上游历史持久化。


**FACT（R3绑定）**：上表产品/测试/资产均保持对应完整SHA，本轮没有App产品delta。可执行c3夹具逐文件hash及最终源码/依赖清单见C3-BINDING.json。C1_R2命名是保留的协议夹具输入，不改名造新输入。旧CLI自检证据来自../C1-R2/c3-fixture-*，本轮未重做、不能称设备验收。

**FACT**：C3状态、lead startup与C3实验startup在独立副本的check/apply均0，详见COMBINATIONS.json；主63文件套件未包含这些内容，也未替换C2资产。相容检查不关闭最终组合运行。C3可用REPRO.md建立最终C1候选，再按其责任集成，最终组合需重新冻结源码/依赖/资产/APK。

**UNKNOWN**：C3-R3负责EngineService每请求pending关联和恰好一次完成、stop/restart清空、旧代末帧隔离；上述success/error/abort/large/interrupt画面、6MiB/单条回显/放大可见、设置页面写入恢复均未有本候选设备证据。交接文字不关闭。W6-A负责正式覆盖及恢复。本轮没有检查设备在线状态或安装APK，不转引历史在线状态为当前事实。

**FACT（执行边界）**：实体队列C3→C2→C4，优先专用模拟器；使用设备前明确归属。用户已授权主动切App，切换后仍断言包名和截图尺寸、每次点按前重新dump，禁系统返回。只在独立测试支持目录配置假provider/扩展、禁止发送用户历史。测试结束按明确测试ID删除自建配置/图片/记录并复读恢复空态；不操作旧被拒清理目录。

**FACT（收尾回读）**：双仓HEAD均与开工一致，共享App跟踪输入无字节变化。发现4项非主基线证据文件变化：C2模拟器日志/工具矩阵、C3续做报告/变更清单；完整前后hash与当前快照见END-STATE.json和INPUT-DRIFT-COMPARISON.json。不认定写入者，不覆盖这些材料。

**FACT**：C3较新续做记录已有其候选手机局部证据；本轮直接从candidate-source.zip读出的归并器SHA为426bf156e8ccffff887f5683caa9752fdf7148a6bc3a28bb09d184de3183d1c9，与本候选24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391不同，所以不能把其APK运行当成本候选通过。C2的两份Android lens补丁已单独记录完整hash，未应用到C1。

**FACT**：BASELINE-CHAIN.json另存七步check/apply及每步manifest/资产完整hash；final-files仅含逐项核对的七文件，不能以全量覆盖方式混入startup。Dart实际解析的64个包目录、2269个源/元数据/工具文件另存FINAL-DART-DEPENDENCIES.json。
