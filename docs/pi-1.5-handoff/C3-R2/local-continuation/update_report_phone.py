import pathlib
out=pathlib.Path(__file__).parent
p=out/'REPORT.md'
s=p.read_text(encoding='utf8')
s=s.replace('但 Android 受控委派尚未跑通，手机、平板、六包启动和内存验收均未闭环。','手机已有一次受控后台子任务完成，但父对话失败，手机完整运行链、平板、六包启动和内存验收均未闭环。')
s=s.replace('没有一次 Android 子代理 run、取消、恢复或子进程退出证据；失败当次卸载前未留引擎日志，根因未知。需先改采集脚本在清理前保存 debug App 引擎日志、进程及 UI，再以隔离假凭证复现。','后续取得一个后台子任务完成 run；父对话显示 faux 响应队列耗尽，整体仍失败。取消、恢复、完整子进程树等未验收。前次模型未就绪的引擎日志缺失，根因未知。')
s=s.replace('手机三次尝试均保留失败记录；','手机先前三次尝试及诊断重试均保留失败记录；')
s=s.replace('本次未重新生成 Android run，不能以 Windows 结果冒充 Android。','本次手机生成一个 Android 后台 run，但父对话失败；不能以 Windows 结果冒充 Android 全链成功。')
addition="""
## 后续手机 faux 运行：子任务成功，父请求失败

**FACT** 诊断复测确认讯飞输入法将探针 probe 转为“飘柔倍”，严格原文检查导致此前未发送。受控 faux 的脚本响应不依赖输入文本，修正后的 phone_probe_ime_fixed.py 仅接受 probe 或实际观察到的转换结果，并将实际发送内容记录为 phone-case-ime-fixed/committed-prompt.txt。

**FACT** 本次 debug APK 的后台 run ID 为 3837e69b-ec97-44c0-b316-a2dd96c5474b；观察到一个 run，status=complete，output-0.log 包含 W4-CHILD-OK；团队 UI 显示子任务成功。runner 实例 e14716be-976b-4803-91d6-8f809b19c1e4 的 close 已观察，exit 0；status、实际 run.tar、UI、进程信息均在 phone-case-ime-fixed/。父引擎 PID 6445，子进程/runner PID 7722，UID 10537，Node v26.4.0；两者 provider 配置均为隔离 faux。父页面显示 w4faux/w4-model、思考关；子模型实际思考档位未独立证实。

**FACT** 同一截图的父对话显示“请求失败”及“No more faux responses queued”，因此即使子任务成功和 runner exit 0，也不能判整条父子对话成功；此失败需修复或定位 faux 响应调度后重跑。未证明重复委派已彻底消除。调试包卸载后复读不存在，输入法未变；记录的两个 PID 在卸载后 ps 中均未出现，但此观察不等于完整后代进程树证明，见 post-cleanup-processes.json。两次新增设备测试各自的系统临时目录均经 APK 哈希校验后清理，见各 case 的 cleanup-temp.json。

**UNKNOWN** 父请求耗尽队列的具体触发链、真正成功的前台委派、取消及异常恢复、子模型思考设置和所有后代退出仍需进一步证据。
"""
s += addition
p.write_text(s,encoding='utf8')
print('report updated')
