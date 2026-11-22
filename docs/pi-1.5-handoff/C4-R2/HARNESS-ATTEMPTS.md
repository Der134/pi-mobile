# 本轮探针与产品失败分列

**FACT**：首次 Base URL 输入通过原 iFly 输入法后，实际 models 值含中文标点及重排；保留于 `tablet/models-saved.actual.json`。该次完整预期比较失败，不能据此归因于 SettingsManager 丢字段。后来切换已有 Gboard，初始仍为拼音；`40-before-save.json/png` 已在保存前记录改写值，没有将它继续作为合格输入。

**FACT**：原探针的 Ctrl+A 没有全选，`43-url-review.json` 仍含前缀。探针改为在已聚焦的假数据字段执行 End 和足量退格，再输入；`45-url-exact.json/png` 复读为精确回环 URL。随后 `models-saved-exact.verify.json` 的完整 JSON 语义比较通过。这里只修自动化探针，未因上述两个输入问题改产品。

**FACT**：两次保存后分别出现相同 Flutter `_dependents.isEmpty` 红屏，见 `29-saved.png`、`47-saved-exact.png`。第二次输入已核准且写盘保留全部预期字段，因此红屏作为独立产品复现进入 `consumer-fix/`，不以输入法问题排除。实际页面的本地 widget 复现显示首个异常为控制器过早 dispose；原始红、绿输出及试验环境失败分别保存。

**FACT**：`consumer-prep/verify_models.py` 初始用了不支持的 `utf8-sig` 编码名；`PROBE-CORRECTION.md` 记录更正为 `utf-8-sig`。更正后从真实 pull 重跑 seed；没有改变假配置或把 expected 当作实际输出。

**FACT**：`runtime_pull.py` 首次 stat 格式带空格，ADB shell 拆参使 `%n` 被当作路径，退出 1；工具回显为 `stat: '%n': No such file or directory`。随后改用不含空格的格式并退出 0，两路径实际设备号和 inode 相同。命令记录 `tablet/commands.jsonl` 保留两个执行；该探针当时复用了 stdout/stderr 文件名，首次对应文件已被后次覆盖，此处错误文字为工具回显转录，不冒充保留下来的原始文件。

**FACT**：安装观察脚本沿用同一 `adb install --no-streaming` 通道，未点击系统安装提示；首试返回用户限制/取消，后试返回 Success。`tablet/install-watch/` 保留观察。提示如何获确认缺直接证据，不能把安装成功归因于更换通道或安全设置。

**INFERENCE（复盘）**：自动化输入必须在提交前复读实际文本，保存页持有的控制器须活到退出动画移除控件之后。依据为上述输入及真实红例；本轮现有规则已涵盖真实入口、回源和最小修改，不另加永久规则。若当前页面或框架生命周期契约改变，需重审该推断。

**FACT**：早期 provider upgrade 已完成安装、设备pull和四读SHA后，探针读取不存在的 `piTgzSha256` 顶层别名失败；`finish_upgrade_binding.py` 只读补齐原 engineAssets 中已验证的值，没有重复安装。`INSTALLED-FINAL-APK.json` 固定指向673e阶段；最新三文件包另用 `INSTALLED-LATEST-APK.json`，不覆盖旧引用。

**FACT**：VM evaluate 返回113、无 compilation service；此失败保留，未启动附加编译服务。随后用VM只读对象协议取得真实commands缓存，初版把每次RPC临时引用ID作为身份而拒绝；修正为读稳定内容及非零identityHashCode的证据另存 `commands-objects-v2.json`。旧失败未改写成成功，没有调用产品方法或注入缓存。

**FACT**：最新包218保存前 gate 再次检出被输入法改写的URL，保存零点击；208的OpenAI前缀匹配遇到已配条目与目录条目两个候选，同样零点击后用新dump明确目录条目。221前台为系统桌面时安全门退出，未截图、未输入；随后等待用户交回，不抢屏。

**FACT**：197截图命令后曾在目视前进行一次只读 runtime pull，随后已实际查看197原图；这一次工具排序不满足技能“截图后立即查看”的严格要求。它没有引入输入/状态修改，也不作为修复归因；其余实际页面截图按采集后目视执行。
