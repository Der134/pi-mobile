# C3-R3 leader复核（2026-11-05）

**INFERENCE（接收结论）**：接收最终组合、输入区修复及已记录的有限手机证据；C3仍开放，取消卡片问题列为优先修复。依据是下列哈希、原始帧、独立重放和widget检查；实际接线修复及设备反例可推翻相应局部结论。

## 关键发现：取消卡片丢失已在本地复现

**FACT**：使用最终归档的原版ChatReducer，按诊断设备trace的真实顺序处理success/error/abort三组帧；success、error结束后各3张卡，abort在最后助手message_end处由3张变0张。最后assistant的stopReason为error、errorMessage为This operation was aborted；agent_settled.aborted=true在其后才到。依据：actual.stdout、device-trace-replay-summary.json和原C3-R3/phone-c1-trace-abort/engine-rpc-trace.jsonl。

**FACT**：当前最终chat_page.dart的_stop只调用SessionManager.abortRun并更新停止等待状态；SessionManager.abortRun做请求/看门狗管理。两者没有调用已有markRunningToolsAborted；最终lib目录也没有该方法的调用点。该方法缺少调用时，终稿搬运条件中的runningTool/aborted未能保留已收到error end的卡片。代码片段与文件SHA见source-excerpts.json。

**FACT**：同一真实帧重放，在send abort时额外调用markRunningToolsAborted的反事实控制组保留3张卡及原图/partial。断言要求三卡的当前行为退出255，控制组退出0；成功/error无卡片损失。依据：cancel-assertion-commands.json、cancel-red.stderr、counterfactual-mark.stdout。复跑程序replay-device-trace.dart默认不添加这个调用，--mark-on-abort仅供明确标记的反事实对照，--assert-three启用三卡断言。

**INFERENCE**：取消意图未及时进入归并器是当前直接修复方向；这解释了本地重放与设备四份XML中都没有卡片的现象，但尚不能排除其他页面/恢复路径缺陷。原六案在测试中手动调用中止标记，不能证明页面接线正确。不把控制组写成产品已修复。

**UNKNOWN**：在真实页面安全接入中止意图、处理请求未写入/拒绝/超时、以及晚到帧和恢复后的效果仍需修改后的完整链路测试。不能仅在测试里补标记来使断言通过。已写入C3-CONTINUE.md。

## 输入、产物和检查

**FACT**：收到的2,159项输出均逐项匹配大小与SHA256。最终源码ZIP的599项全部匹配冻结源清单；七个C1交付文件均已含R2修复，与C1-R3相同。此前旧C3候选缺R2的结论限于历史归档，不适用于本次final-ui候选。依据：input-verification.json、source-verification.json、seven-files.json。

**FACT**：主APK的SHA256为11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb；诊断APK为29be1b8013653a48bcd0c301e2aaecc4a1d2e77f6daca7e6089fb1ce1f5037b4。两者ZIP检查通过，内嵌资产都为65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c、13/1.5.0。依据：apk-verification.json；两种二进制没有混同。设备安装包匹配依照归档installed-apk等记录核对，本轮未重新安装或操作设备。

**FACT**：输入区修复在全新临时副本独立检查：对最终真实PiComposer执行归档widget测试，撤去产品补丁时溢出失败（退出1），恢复最终源后通过（退出0）；点击统计条断言也通过。锁文件仅允许行尾差异并恢复原字节，产品源最终恢复原字节。依据：layout-result.json、layout-commands.json及layout-before/after日志。没有据此声称所有尺寸和字体缩放均通过。

**FACT**：归档final-ui/final-result.json与原始日志能对上六案、304次旧回放、空输入255、analyze0、logic63/63和runtime36。本leader没有再次批跑这些完整套件；本次新增验证集中在真实设备帧反例和输入区红绿检查。

**FACT**：三个诊断trace已按generation/id重新核对请求与工具事件；各自只记录generation1、各工具1 start/3 update/1 end，观察终点pending为空。依据：trace-verification.json。这一观察不证明引擎停止后writer close、进程退出、全部后代退出或恢复成功。诊断构建的同步落盘也可能改变时序，仍需主包复验。

## 已直接修正与交接

**FACT**：将C3-R3/REPORT.md中“卡片是否丢失尚未知”更新为本次已取得的本地反例及修复方向，保留实际修复/设备关闭条件，原件及原manifest在before/。同步更新该报告的清单条目，数量仍2,159；记录于report-correction.json。没有修改产品代码或重打APK。

**FACT**：手机截图中的软键盘占据下部导航位置；自动脚本在当前XML找不到“引擎”时退出，随后正常停止/启动/恢复确实没有执行。没有证据把这个采集失败归为引擎停止失败。续做须走真实可见的应用内导航，不能去掉安全断言或用固定坐标硬点。

**UNKNOWN**：取消修复、large/interrupt、旧代末帧、C3生命周期、六包慢启动/内存对比、平板最终候选、正式App精确历史测试记录仍需C3后续取得证据；startup依旧为独立实验，未包含在本次主APK，C2替换资产也不得暗中纳入。正式签名/覆盖安装/恢复归W6-A。

## 收尾与复盘

**FACT**：C3本轮两个独立临时根复读状态及本leader自建根清理情况见cleanup.json；旧审批拒绝目录未触碰。共享App跟踪状态及最终文件复核见FINAL-CHECKS.json，未提交git。

**FACT**：初次探索重放为了对照在abort发送点自动标记，结果三卡保留；确认实际页面无该调用后，改为默认原帧行为并单独运行显式控制组。device-trace-replay.stdout为最初控制组历史输出，最终判断只使用actual.*和cancel-assertion-commands.json，不用初次结果冒充实际行为。

**INFERENCE（可复用教训）**：单元测试主动补入页面缺失的调用会掩盖接线缺陷。现有AGENTS对实际路径、真实证据及没有证据不写通过的规则已足够；本轮不增加永久规则。
