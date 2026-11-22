# 独立 Flutter UI 竞态实验

## 实验边界

**FACT**：本目录运行真正的 Flutter widget 测试，挂载生产 `PiPocketApp → Shell → IndexedStack`，使用原 EnginePage/EnginePane、会话卡片、导航及 PiComposer 回调。通过 `tester.tap` 和输入法发送事件交互，不直接调用切换/启停管理器代替点击。Flutter 与依赖均使用本机已有缓存，未增加第三方依赖。

**FACT**：原宽屏 Shell 在 debug 渲染时触发 `ui/primitives.dart:712` 标题 Row 的无界宽度异常。原始失败保留于 `shell-layout-failure.log`。为了执行交互，**仅临时副本**移除 PiSectionLabel 的 Spacer；因此这是有标题布局适配的 UI 实验，不能当作原 APK 外观、布局或安卓真机验收。按钮、页面回调和管理器方法体未为复现改写。

**FACT**：其他临时适配是：EngineService 的 Process 导入指向本地进程适配器；EngineSetup 指向系统临时目录并报告固定资产状态；通知权限辅助替换为空操作；平台 MethodChannel 由测试返回固定值，SharedPreferences 用其官方测试缓存。65 个文件的生产/临时副本哈希见 `source-manifest.json`，不同的四个文件恰为 `engine_service.dart`、`engine_setup.dart`、`notification_permission.dart`、`ui/primitives.dart`。

**FACT**：固定响应进程是实际 `dart.exe child.dart`，通过 stdin/stdout JSONL 返回固定状态；不执行 Node/pi，不接入供应商。收到 prompt 即报错，测试未发 prompt；一次性 CLI 通道返回固定空列表。所有工作区、会话夹具和进程观察文件位于本轮系统临时目录。未运行 ADB、未操作用户平板数据或凭证。

**ASSUMPTION**：固定进程成功接受 switch_session 并返回当前路径；它不模拟 pi 的全部工具、退出和会话持久化行为。实验验证原 UI 是否放行并发调用、客户端状态是否错配及 kill 目标，不验证模型行为。

## 按钮、事件与最终状态

**FACT**：最终完整批次三组各一次，均满足目标断言且 Flutter 报告 All tests passed：`cross-7.log:13–32`、`sessions-3.log:15–18`、`workspace-3.log:8–18`。历史另有各组一次成功，但夹具经历调整，不能合并宣称同一条件下 2/2 或故障发生率；排错失败和自然窗口未命中均保留。

以下为 **FACT**；各组最终成功日志及历史失败/成功次数由 `verification.json` 逐项列出，不将失败或未完成记录计为复现。

| 用例 | 真实 UI 操作与控制点 | 按钮/输入状态 | 最终状态及断言 |
|---|---|---|---|
| `cross` | 聊天侧栏启动 → 导航到引擎页 → 点停止 → 暂停原 stop 的 300ms 延迟后续 → 导航回聊天 → 点侧栏启动 → 释放停止后续 | 整页“启动引擎:false / 强制重启:false”；另一侧栏“启动引擎:true”；新启动的子进程创建后才释放 stop | kill pid 等于新进程 pid；旧进程尚未退出，新进程退出；客户端 status=crashed；日志包含 BEFORE/FINAL 与两个 pid |
| `sessions` | 点击普通会话 A → 在真实 A 头行 openRead 处挂起 → 点击 B → 等 B 提交完再释放 A | 原 B 卡片 InkWell.onTap 非空，日志为 `BUTTON B enabled=true while A suspended` | currentSessionFile=B，WorkspaceManager.currentPath=A，cwdOverride=A；三个值均作断言 |
| `workspace` | 侧栏点启动 → 暂停 nativeLibraryDir（已捕获 cwd=A）→ 在原 PiComposer 输入 `/cd B` 并发送 → 等配置更新后恢复启动 | 启动按钮已禁用；原输入框仍接受 `/cd`，发送回调在 starting 时执行 | 真实子进程的 workingDirectory 参数=A，而 currentPath/override=B；均作断言 |

**FACT**：跨页用例先记录同一页面按钮被禁用，再实际点击另一个页面的可用按钮；没有绕过 disabled 回调。会话用例使用普通卡片点击，未开启批量多选。工作区用例验证的是聊天 `/cd` UI 入口，**未验证目录选择器按钮路径**。

**FACT**：日志 `STATUS virtual=...` 是 Flutter 测试时钟，不能当墙钟手势耗时。最终 cross 使用 Zone 对原 `Future.delayed(300ms)` 的调度后续显式暂停/释放，并打印 `GATE stop 300ms continuation paused`；生产 stop 方法体未改。此控制保证命中已知交错，不能用于估计真人能否在 300ms 内完成操作。

**FACT**：历史无显式 stop 调度门的运行中，一次进入竞态并满足断言，另一次未命中窗口：旧进程在新进程创建前已被 kill，`expect(killed,isEmpty)` 失败。该记录证明环境时序会改变结果，不说明缺陷已消失，也不能据此计算用户发生率。所有原始尝试日志保留，具体文件列在 verification.json。

## 更新结论

**INFERENCE / R04-C，P2 维持**：由“静态代码可达 + 管理器测试复现”补强为“实际 widget 导航及按钮交互能放行该调用序列；控制 stop 后续后，真实本地子进程出现 kill 新、旧仍在的结果”。该结论只直接覆盖 R04-C；R04-A/B 的真实 UI 动态实验本轮未做。自然窗口命中率仍 UNKNOWN，不升 P1。

**INFERENCE / R05，P2 维持**：实际普通 A/B 卡片未统一防重入，受控文件延迟下能形成原已确认的会话 B、工作区 A 错配；跨入口锁缺失已获得 widget 行为证据。未证明高频、数据丢失或真实 pi 运行目录错误。

**INFERENCE / R05-start，P2 维持**：实际聊天输入和发送在 starting 期间可进入 enterWorkspace。启动目录与配置分歧获得 widget 行为及真实本地进程启动参数证据。返回语义仍为“下次启动生效”，不能写作虚假“已进入”。

**UNKNOWN**：原 APK/安卓布局、触摸时间、真实进程/服务效果与发生率，需要独立安卓测试安装验证。标题 Spacer 适配也使本实验不能用于原布局的点击坐标或外观验收。

## 复跑与证据质量

```powershell
python F:\workspace\pi-mobile\_scratch\runtime-widget-2026-11-03\run.py
python F:\workspace\pi-mobile\_scratch\runtime-widget-2026-11-03\verify.py
```

**FACT**：run.py 支持参数 `cross sessions workspace`，每组使用新 Flutter 测试进程；输出按递增编号保存，不覆盖此前尝试。verify.py 检查成功断言、Flutter “All tests passed”及清理标记，复核生产 65 个 Dart 文件与 ZIP 一致，并记录最终夹具哈希。早期依赖图、接口、路径和定位失败仅为环境排错，不计为产品竞态复现。

**FACT**：本次未修改生产代码；根 TODO、CHANGELOG 更新问题结论。临时目录及测试进程的独立收尾检查见 `cleanup-verification.json`。

**INFERENCE / 复盘**：本轮最重要的证据限制是明确记录标题布局适配及调度门，并保留未命中窗口的运行；局部按钮禁用与跨入口互斥继续分开判断。无需增加 AGENTS 规则或长期记忆。
