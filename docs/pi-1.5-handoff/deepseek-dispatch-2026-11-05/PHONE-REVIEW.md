# 本轮手机证据与后续复跑边界

**FACT**：本轮只操作手机3B1647011PA00000的独立debug包，未操作平板或正式App。APK为C3-R4/final-v2/pipocket-C3-R4-v2-debug.apk，source及设备回拉SHA256同为c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6。它是pi1.5.0/asset13，不是schema14或最终集成包。来源：lead/direct-fixes/phone/installed.json及commands.jsonl。

**FACT**：新装资产完成后仅加载本轮本地probe provider，端口18876、假key、模型名probe-c1-r2/c1-r2。通过App设置关自动压缩/重试并复读均false；原输入法记录并暂换Gboard。未读取用户真实凭证配置。来源：fixture.json、staged.json、settings-state.json、ime-baseline.txt及公开probe源码。

## 已获得的窄范围事实

- **FACT**：新会话large请求serial1响应641425字节；serial2后续请求携本轮A/B/C tool result，终稿C1 final large可见；UI分别显示A3.6s/B4.8s/C6.0s、FINAL文字和图片。来源：server/requests.jsonl、finish.jsonl、large-first-observe.xml、large-first-cards-5.xml、large-first-final.png、large-first-card-a-b.png。
- **FACT**：取消序列先见partial-C-3，点停止后A/B/C卡均为失败终态，保留partial-X-3及图片，显示19.1s。来源：abort-first-partials.xml、abort-settled.xml/png、abort-cards-a-b.xml/png。不是“取消所有情况都通过”。
- **FACT**：TAB焦点迁移后键盘收起、底部引擎导航恢复；ESC和菜单开闭未解决。未使用Android系统BACK。来源：abort-focus-next-readback.json/xml和随后截图/commands。
- **FACT**：从App按钮正常停止、再启动，随后success/error均产生后续请求和C1 final success/error文本，部分可见FINAL卡具图。来源：sequence-normal-stopped.json/xml、sequence-success-final.json/xml/png、sequence-error-final.json/xml、server/requests.jsonl。没有完整进程树/FD/writer-close跟踪，不能单凭页面关闭生命周期行。

## 不得通过的最后一轮large

**FACT**：error后按原步骤6次上翻再输入large；输入脚本最后的精确文本layout仍在运行，leader尚未等其自然结束即发了发送点击。该脚本随后因AndroidCLI idle采集失败退出1；后续layout也失败，stderr提示可用--no-idle。这是可避免的操作顺序错误，不能以先前精确文本文件存在替本轮门成功。

**FACT**：服务器serial8确为large、serial9携本轮3个tool result；最后截图显示19条/3轮/6步、无停止生成按钮，但未采到清晰最终文字/三卡终态或安全原始App帧。来源：requests.jsonl、sequence-large-poll-0-cli.stderr、sequence-large-before-freeze.png、commands.jsonl。不把这轮记为完整通过，也不据此断定原185秒归因已解决。

**INFERENCE**：后续优先补测试发送门，再比较新会话与取消/重启/滚离底部序列；服务器有followup仍不足以判断App收帧/归并/绘制是否完成。原C3失败须与本轮不同观察条件并列，不能挑成功覆盖失败。

## 工具与诊断限制

**FACT**：旧uiautomator dump在AndroidCLI instrumentation启动后失败；采集改为AndroidCLI全窗口JSON，仅App节点转换成辅助XML。早期XML encoding='utf8'导致中文解析报invalid token，改为标准utf-8后工作；JSON是原证据，XML为映射。旧失败未冒称产品缺陷，脚本不可不经审查原封重跑。
**FACT**：本地faux响应生成未改，仅加元数据/finish记录；finish回调捕获全局serial且未记录close。缺finish不能证明响应没收到：小响应含[DONE]，客户端可能在res.end之前主动关闭。它不能单独作为接收oracle。后续需固定请求局部id并加close/destroyed/已写字节元数据，保持响应内容不变。
**UNKNOWN**：原185秒问题是App产品、观察/夹具、条件时序或多因子，尚缺同一失败时的分层帧与像素链；由DS3给脚本、DS6复现，不能猜测截断/延时修复。

## 清理和设备交接

**FACT**：已按安装SHA身份停独立debug，删除probe-direct-c3.ts和probe-c1-r2-image.png并test -e复读不存在；恢复com.iflytek.inputmethod/.FlyIME并复读；移除本轮reverse18876并复读；卸载独立debug并pm path复读不存在；按PID+命令行校验后停止自有Node服务器。来源：phone/CLEANUP.json、SERVER-CLEANUP.json。

**FACT**：AndroidCLI自动安装的com.android.cli.interact.instrumentation首次安装时间2026-11-05 14:07:19，属于本轮；该辅助包随后也已卸载并复读不存在。来源：HELPER-CLEANUP.json。本轮未卸载/清空正式App，没有把平板归属改为已清理。

**FACT**：当前设备记录phone=RELEASED，tablet仅记录本轮未操作；新DS6先现场复核和领取自己的LEASE。root系统TEMP保留未完成候选等待本次交接审核，旧拒删根没有尝试清理。本文件不授予其他worker操作设备。

