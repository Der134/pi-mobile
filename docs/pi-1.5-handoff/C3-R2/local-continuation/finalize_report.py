import pathlib
out=pathlib.Path(__file__).parent;p=out/'REPORT.md'
s=p.read_text(encoding='utf8')
s=s.replace('手机已有一次受控后台子任务完成，但父对话失败，手机完整运行链、平板、六包启动和内存验收均未闭环。','手机已通过一次受控后台委派及父完成通知回合，但其他手机生命周期、平板、六包启动和内存验收均未闭环。')
s=s.replace('后续取得一个后台子任务完成 run；父对话显示 faux 响应队列耗尽，整体仍失败。','双响应夹具一次后台子任务完成但父对话队列耗尽；随后三响应夹具取得一次后台完整通知回合通过。')
s=s.replace('本次手机生成一个 Android 后台 run，但父对话失败；不能以 Windows 结果冒充 Android 全链成功。','本次手机取得一个后台委派及父完成通知通过；前一双响应夹具父回合失败证据也保留，不能推广到其他 Android 场景。')
s += """
## 手机三响应夹具复测结果

**FACT** 检测并正常确认本轮自行放置的测试扩展后，手机上单独运行一次后台委派，run ID ce593187-8048-4a72-8fee-288f4b8e74b9。固定 faux provider 进程记录为父 PID 16357、子/runner PID 17267，UID 10546、Node v26.4.0；观察到一个 run，status=complete，子任务输出 W4-CHILD-OK，runner close observed、exit 0，团队页面显示成功，父页面包含 background acknowledged 且未显示请求失败。独立校验见 phone-case-trust-fixed/result-verification.json；截图、状态、terminal、run.tar、源输入与完整操作记录保留在该目录。父页面 w4faux/w4-model 思考关，子模型的思考档位仍需独立元数据，不能以父档位推定。

**FACT** 卸载后 debug 包不存在，记录的父、子 PID 均未在 ps 输出中出现；此为有限时点观察，不等同于所有后代生命周期都已证实。输入法复读不变；本次单独临时目录核验 APK 哈希后已删除。前一次父响应队列耗尽仍是失败证据，不被本次覆盖。

**UNKNOWN** 这是一次手机后台完成用例，未覆盖前台、取消、停止/重启、异常退出/恢复、快照、缺 node、不可写、损坏状态、全部后代退出与平板。六包冷启动和内存测量亦未完成，C3 不关闭。
"""
p.write_text(s,encoding='utf8')
changed=out/'CHANGED_FILES.md'
t=changed.read_text(encoding='utf8')
t += "\\n- device-fixtures-followup/、phone_probe_followup.py、phone_probe_trust_fixed.py 和 phone-case-followup/、phone-case-trust-fixed/：三响应假模型及后续手机证据，保留信任对话框超时与独立成功运行。\\n"
changed.write_text(t,encoding='utf8')
print('final report updated')
