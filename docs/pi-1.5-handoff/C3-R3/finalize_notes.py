from pathlib import Path
p=Path(__file__).resolve().parent
report=p/'REPORT.md'
old=report.read_text(encoding='utf8')
old=old.replace('## 最终主组合的宿主检查','## 历史组合（加入输入区修复之前）的宿主检查')
old=old.replace('## Android 与 APK','## 历史组合的 Android 与 APK')
old=old.replace('**FACT** 主组合不含 startup 候选。','**FACT** 当时的组合不含 startup 候选。')
prefix='''# C3-R3 当前结论：未关闭

**FACT** 下述“最终候选”取代本文件保留的历史组合：它在 C3 状态、C1 v1、leader guard、C1-R2 两个补丁基础上，增加输入区统计行溢出修复和对应测试。它不含 startup 实验补丁。历史记录和旧 APK 结果均保留，不可代替最终候选的验证。

**FACT** 最终源码归档 final-ui/candidate-source.zip 的 SHA256 为 0f03aff21856ff0e3154c540b09247fc76256433fe823fb08c6434ef37d9bbab；599 文件、归档校验通过。锁文件 SHA256 为 fb0a8de86872842e480f04e45b98e69b4a5a3e2b7fa94c49fbf89434bcf59a54。主调试 APK final-ui/pipocket-C3-R3-final-debug.apk SHA256 为 11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb，资产 pi.tgz SHA256 为 65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c，assetVersion 13，Pi 1.5.0；构建源码镜像 282 文件核对、Gradle 构建、ZIP 检查通过，详见 final-ui/apk-binding.json。

**FACT** 最终冻结组合重新运行六个 C1-R2 多工具归档帧、304 次旧回放、空重放拒绝、analyze、完整逻辑 63/63、相关 runtime 36 项，预期结果均满足，退出码见 final-ui/final-result.json 与原始 stdout。测试前后源码差异为空。新输入区修复先由独立 widget 测试复现溢出，修复后静态分析与测试通过，详见 ui-before.stdout、ui-refined-test.stdout、ui-refined-analyze.stdout 和 final-ui 补丁。

**FACT** 手机上的最终主 APK 实际安装包哈希与 11994062340c6544494f90a2317e202e3c72b2ce0937a5561f17ad0838e294bb 一致。一次 faux success 用例显示 A/B/C 三张工具卡、FINAL-A/B/C、各自图片与耗时；原始截图、分次 UI dump 和服务端日志在 final-ui/phone-c1-final-success/。截图和 UI dump 顺序采集，非同一时刻。截图 response-0.png 所见输入区无先前的溢出条，不推断所有屏幕宽度均已设备验收。

**FACT** 原始 RPC 跟踪使用单独诊断 APK，SHA256 29be1b8013653a48bcd0c301e2aaecc4a1d2e77f6daca7e6089fb1ce1f5037b4，包含 trace-only.patch 和编译定义 C3_R3_TRACE=true；与主 APK 不是同一二进制。它使用同资产、锁和产品源码，夹具仅将执行延迟改为受控 1200/1600/2000 ms。其 analyze 和 runtime 自检分别通过，详见 trace-apk-binding.json 和 trace-commands.jsonl。

**FACT** 诊断 success 和 error 各一次：真实 EngineService 各有 r1–r14 每个请求发送一次、完成一次，观察终点 pending 为空；A/B/C 各一个 start、三个 update、一个 end。error 的 B 卡显示失败、partial-B-3 与原图，A/C 分别显示成功终稿和图像。帧、UI、图片哈希、用例及时间均在 phone-c1-trace-success/、phone-c1-trace-error/；App 原图与终稿缩放图哈希不同，不应误判为同一字节图片。

**FACT** 诊断 abort 用例发送一次 abort RPC，r1–r15 各发送和完成一次、观察终点 pending 为空；三个工具 ID 各一个 start、三个 update、一个 error end。取消前界面 C 卡显示 partial-C-3 和图片；取消后界面显示已中止，但四次复查未采集到三张工具卡。随后由于引擎导航目标不可见，脚本安全停止并以 exit 1 记录；未执行所计划的停止、重启和新请求。见 phone-c1-trace-abort/engine-rpc-trace.jsonl、engine-trace-summary.json、before-abort.xml、abort-review-*.xml、failure.txt。**UNKNOWN** 卡片是否丢失、归属是否正确及根因尚需回源结合真实帧复现；不可仅以宿主归档六案通过断言真机取消通过。

**FACT** 每次该轮诊断设备用例结束后复核并卸载专属 debug 包、移除该用例 reverse 和自行创建的传输目录；取消用例前后输入法均为用户选择的 Gboard。未读取真实用户凭证。旧 C3 临时目录曾被自动审批以 blocked by policy 拒绝，保持原状，不绕过。

**UNKNOWN** 手机 C3 前后台委派、生命周期、异常恢复、缺 node、不可写、损坏状态、子进程终止等仍待最终主 APK 完整实测；慢启动六包、输入编辑与切会话、三种扩展内存对比未完成。手机上的 C1 large、interrupt、取消后卡片和停止重启亦未关闭。平板本轮仅 ADB 在线，无该 APK 安装和用例证据；模拟器未测，不能由手机替代。正式 App 的精确旧测试记录仍需安全识别与处理；W6-A 负责正式升级恢复。

**INFERENCE** 用户切换为 Gboard 后，直接按键组合能准确输入探针；设备的 ADB clipboard 命令不可用，因此本轮未修改系统剪贴板。

---

'''
report.write_text(prefix+old,encoding='utf8')
with (p/'CHANGED_FILES.md').open('a',encoding='utf8') as f:
 f.write('''\n**FACT** 以上旧段落描述修复前历史组合；当前最终主组合为 final-ui/candidate-source.zip、final-ui/pipocket-C3-R3-final-debug.apk。输入区产品与测试差异分别为 final-ui/composer-overflow-product.patch 和 composer-overflow-test.patch；最终检查及对应脚本均在 final-ui/。\n\n**FACT** trace-only.patch、pipocket-C3-R3-trace-debug.apk 是单独的诊断版本，phone-c1-trace-* 为其对应设备证据；不能混同最终主 APK。\n''')
with (p/'DEPENDENCIES.md').open('a',encoding='utf8') as f:
 f.write('''\n**FACT** 最终组合在上述锁与 C1-R2 基础上增加输入区产品/测试补丁；最终归档及 APK 哈希见 final-ui/candidate-archive.json、final-ui/apk-binding.json。实验启动补丁未包含在最终主 APK；诊断 APK 另有 trace-only.patch 与编译定义。\n''')
print('notes updated')
