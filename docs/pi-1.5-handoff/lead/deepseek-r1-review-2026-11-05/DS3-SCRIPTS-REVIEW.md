# DS3-R1 独立脚本审核

**FACT 事实**：本审查只读原DS3-R1交付；动态反例调用原Device、CaseA及ScriptedTransport/FakeWorld，未调用真实ADB/设备、未读真实凭证、未改产品或封存源码。Python均以-B运行。反例属于脚本拒收证据，不是设备失败/通过证据。

**INFERENCE 推断**：原R1已明显收紧旧layout/终态判据，但仍不应作为DS6正式验收入口。root已修的整数timestamp、随包fixture和wrapper小问题，与下述跨运行身份/当前会话关联缺口分开；这些核心问题需要DS3续做后再审核。

## R3R1-1：完成状态可跨设备/候选/新tag复用为PASS（P1）

**FACT**：`tools/ds3r1/cases.py:102–108`不核对已存run-state的name/tag/serial/package/APK/config就载入；`136–151`在phaseIndex达到长度时直接`_finish(PASS)`，无前置身份复查。CLI的`--resume`只控制是否传入visual approval，不控制是否允许载入既有state，因此未写--resume也会复用。

**FACT**：本轮先用原CaseA跑完一个明确模拟的合法正控并批准其模拟截图；随后换成不同serial、不同APK摘要、新tag，但保留同一gateStateRoot，重新构造原Device和CaseA。新用例仍exit0/PASS，transport调用数为0，结果tag仍为旧LEGITIMATE-FIRST-CASE。来源：`ds3-state-proofs.py`、`DS3-STATE-PROOFS.json.completedStateReused`。这不是手写PASS对象，是原执行器分支的实际输出。

返工条件：运行身份须绑定case类型/variant/tag、serial/package、实际候选、配置/夹具身份和状态目录；新运行拒绝旧完成/失败/不匹配state，显式resume只能继续同一未结束运行。不能只靠操作者改目录防误用。新增“已完成→新tag/新设备/新APK不执行也PASS”负例，要求非PASS/零设备输入。

## R3R1-2：视觉暂停恢复后直接信任旧APK缓存（P1）

**FACT**：`device.py:98–99`直接从磁盘installed-apk.json取sha；`cases.py:136–148`批准暂停后跳到下一阶段，不重跑preflight。`device.py:436–443`发送时只比较缓存sha和包存在，未重新比对当前安装字节/安装身份。跨进程恢复期间设备包可能已经更新，该缓存不能作为当前绑定。

**FACT**：模拟正控在A5截图暂停后，更换transport使下一次APK pull会返回不同字节；重新创建Device/CaseA并按原sha批准，恢复仍PASS，新增阶段没有任何APK pull。记录包含原cachedApk与模拟新已装字节摘要，二者不同；未对真实包做任何更新。来源：`DS3-STATE-PROOFS.json.resumeUsesCachedApk`。

返工条件：resume重新核已装APK与serial/package/候选身份，或以可证当前安装身份失效缓存并在必要时重拉字节；不能仅pm path存在或重用旧hash。所有设备动作前的错误APK应fail-closed，不先force-stop/导航再等发送门失败。新增暂停后换包、跨设备复用缓存负例。

## R3R1-3：可见provider与被读session未绑定当前会话（P1）

**FACT**：`device.py:444–446`只要求一个可见按钮以probe-开头，未要求等于配置fakeProvider。`session_probe.py:104–109`按ls -t取最新文件`paths[0]`，不是App当前session路径；session JSONL也未按当前分支parent链解析，采用文件中顺序最后的model_change。`send_blockers`由该文件决定provider/model，因此“最近写入文件的模型”不能直接证明当前聊天模型。

**FACT**：本轮只让模拟真实形状的可见provider按钮变成probe-other-provider，而session文件仍为配置probe-c1-r2；原Device.preflight/send实际允许一次发送且sendObserved=true。来源：`DS3-STATE-PROOFS.json.visibleProviderMismatchAllowed`。该反例证明UI与session不一致未被拒；本轮没有模拟或声称真实付费调用。

返工条件：可见provider须精确核对；取得并绑定App当前会话/分支的真实身份，后续bind_round不能重新任意选择最新文件。若现有入口无法取得，应明确阻断并补最小可审查的只读状态来源，不猜路径、不用旧session满足假模型门。补最近文件≠当前会话、可见probe不同、切分支后旧model_change等负例。

## 已由root处理的小问题与wrapper建议

**FACT**：原`SessionProbe._ts_ms`只支持ISO字符串，而归档真实session用户消息`message.timestamp`是整数毫秒，且parse优先选它，因此原版bind_round会失败。root已独立完成该项真实归档红绿及隔离修正；本审查不重复改源。

**FACT**：原`tools/run-ds3r1-cases.ps1:20–24`切到DS3-R1根，但模块在tools/ds3r1。以原根为cwd执行python -B -m ds3r1.cli --help实际报ModuleNotFoundError；`27–28`默认--out checks/...还会指向封存证据。root已在修wrapper，不重复实现。

最小wrapper合同：将模块搜索路径明确指向本脚本tools目录，保持/恢复调用者cwd和原PYTHONPATH；输出要求调用者指定新目录或生成唯一系统TEMP，不能写原checks；Config/Out先转绝对路径；不以切到tools后又把相对config解释错位置；保留真实exit。运行negatives/archived-probe只写新输出，不在封存树创建pyc。

**UNKNOWN**：视觉approval只比pending记录中hash，未重新核文件当前字节或绑定当前设备状态；本轮未扩展独立动态反例，不把它单独写成已复现欺骗。应在核心运行身份修复时同时核截图当前摘要/所属run/phase，人工目视仍由DS6/leader真正执行。

## 可保留范围与材料

**FACT**：原R1的18项负例/正控覆盖旧缺陷的有价值边界，root已在便携小修副本重跑18/18及归档9项。它们不覆盖上述跨state/恢复和当前session错配。R1明确无产品补丁、设备与185秒归因开放，这个口径正确，不能据脚本正控关闭四行。

**FACT**：`DS3-STATE-PROOFS.json`和脚本均在本审查目录；新模拟TEMP登记于`DS3-STATE-PROBE-TEMPS.json`，留给root核后清理，未碰任何旧拒删/签名策略阻止根。原交付未修改，本审查未运行重资产套件、真实子进程或设备命令；唯一命令行模块发现验证是本机Python --help，在导入失败前结束。

**INFERENCE｜建议**：DS3-R1核心设备执行仍暂缓，先修三项身份/状态合同并交无设备反例，再由DS6在同一最终APK先手机后平板；root小修可作为局部增量保留，不能替这三项功能合同背书。
