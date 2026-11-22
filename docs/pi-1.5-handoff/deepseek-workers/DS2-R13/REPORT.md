# DS2-R13 工作汇报（2026-11-09）

> 汇报对象：leader。前序：[DS2-R12](../DS2-R12/REPORT.md)。细节与证据索引：[README.md](README.md)。
> 环境：用户已配置 provider，全程 **deepseek-flash、思考关**；设备 = 平板 `02888C1205441540`。

## 1. 结论摘要

1. **FACT**：四类扩展弹窗 primitive（select/input/confirm/editor）在 debug 包全部跑通（本地命令触发，零模型调用），
   每类都有 App 原生 UI 截图 + 扩展侧返回值（probe log）+ 引擎 `[ext-ui …]`/reply 帧。
2. **FACT**：multiSelect 路径端到端跑通（deepseek-flash）：工具结果 `"Which features do you want?"="Alpha, Beta"`，
   助手 `You selected Alpha and Beta.`。
3. **FACT**：用 **真正的 release 构建**（AOT、debuggable=false、asserts 关闭）以"同包名+debug 签名"覆盖安装，
   复用已有数据后四类弹窗再次全部成功、App 无异常；随后恢复 R12 debug 包并复核哈希与数据。
   ⇒ R12 输入弹窗修复在 release Dart 语义下未复现任何异常；结合源码事实（该断言仅 debug 生效），可判定 R12 红屏为 debug-only。
4. **FACT**：收尾干净——测试配置删除并复读空态，引擎停止，用户 provider 配置保留未导出。

## 2. 四类弹窗（debug，FACT）

| primitive | 作答 | 扩展收到 | 结果 |
|---|---|---|---|
| select | 点 probe-opt-A | `probe-opt-A` | 正常，App 存活 |
| input | 输入 probe-typed-input → 发送 | `probe-typed-input` | 正常 |
| confirm | 点「是」 | `true` | 正常 |
| editor | 保留 prefill → 发送 | `probe-prefill` | 正常 |

证据：`evidence/tablet/ui-1..5-*.png`、`probe-ui-dialogs.log`、`r13-engine-log-after-restore.log`（22:58 段）。

过程教训（FACT/INFERENCE）：把弹窗放在 `session_start` handler 里会让 pi 发出 select 后立即 `异常退出 code=0`；
改为命令 handler 触发后正常。**扩展不应在 session_start 里阻塞等待 UI 回执。**

## 3. multiSelect（FACT）

模型按提示调用 `ask_user_question(multiSelect:true)`；App 以 input 弹窗显示题目+选项+说明；输入 `1 2` 提交；
会话 JSONL 记录 toolResult `"Alpha, Beta"`，助手 `You selected Alpha and Beta.`。截图 `multi-1/2-*.png`。

## 4. release 语义复验（FACT + INFERENCE）

- **FACT**：构建了真 release 变体：`libapp.so` 有、`kernel_blob.bin` 无、`debuggable=false`、AOT；
  sha `4bce7222…`（147 MB，测试专用包名/签名，构建配置见 patch，**不得用于发布**）。
- **FACT**：覆盖安装到同包名测试包（数据保留），release 运行期四类弹窗全部成功
  （probe log pid 32026：select/input/confirm/editor + done；23:10:30–23:10:56）。
- **FACT**：测试后恢复 R12 debug APK，安装态 sha = `bbfd8619…`，provider/model 与设置数据保留。
- **INFERENCE**：R12 的 controller 生命周期缺陷在 release 下不会触发断言（`ChangeNotifier.debugAssertNotDisposed` 仅 debug），
  且实机 release 语义下四类弹窗均正常 ⇒ 该崩溃可判定为 **debug-only**。
- **未覆盖**：正式 release 包（release keystore、`com.pipocket.pipoc`、覆盖升级/数据迁移）仍未验证。

## 5. 收尾（FACT）

- 删除 `engine_args.json`、probe 扩展与日志、`settings.packages`；复读空态；
- 引擎停止、无 pi/ServiceRecord；App 前台正常；测试包 = R12 debug（1.4.4-debug）；
- 用户 provider/model 保留未导出；正式包、用户数据、R10–R12 交付、共享仓库未改。

## 5.1 收尾补充（FACT）

覆盖安装杀进程会遗留 `engine_active` 标记 → 下次前台自动拉起引擎（设计如此）；最终收尾改为
「先点停止引擎（标记删除）→ force-stop → 重启 → 等待 25 s 复读」：无 pi、无标记、无 ServiceRecord，App 前台正常。

## 6. UNKNOWN

1. 正式 release 包与覆盖升级/恢复路径未验。
2. 弹窗超时自动关闭（宿主取消路径）未测。
3. multiSelect 的 `; custom` 混合输入、editor 实际改写文本未测。
4. 手机端未验（无手机连接）。
5. 原始「清理超时」根因仍未复现。

## 7. 建议

1. 若要把 R12/R13 结论推进到发布级：用正式 release 签名构建候选包，在平板验证弹窗与引擎生命周期，再做正式包覆盖升级/回滚演练。
2. 补测弹窗超时取消路径（可给 probe 扩展加"不回答即超时"场景 + pi 扩展 UI 超时配置）。
3. 手机端可用时做同一套 probe 冒烟。
