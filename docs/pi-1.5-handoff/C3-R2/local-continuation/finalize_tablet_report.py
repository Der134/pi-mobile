import pathlib
out=pathlib.Path(__file__).parent;p=out/'REPORT.md'
s=p.read_text(encoding='utf8')
s=s.replace('ADB 在线；本次只读复核，未发现本轮 debug 包；输入法状态在 device-preflight-final.json。','ADB 在线；本轮安装被系统拒绝，未安装 debug 包；输入法状态在 device-preflight-final.json 和 tablet-case-confirmed/ime-after.txt。')
s=s.replace('本轮未安装、未点按，手机结果不能替代。先读取前台及安装确认，正常处理系统提示，再单独完成同样运行与清理；旧 INSTALL_FAILED_USER_RESTRICTED 只说明那次安装被拒。','本轮候选未安装成功，手机结果不能替代。USB 提示、正常继续安装点击及仍然被拒的证据见下；必须先使安装成功并独立验收。')
s=s.replace('平板未安装本次 debug。','平板本次安装未成功，最后复读 debug 包不存在。')
s += """
## 平板安装尝试：未通过

**FACT** ADB 当前设备 02888C1205441540、物理尺寸 2136×3200。本轮独立候选包安装三次均返回 INSTALL_FAILED_USER_RESTRICTED，原始 adb 输出保存在 tablet-case*/install.txt；该错误不证明用户主动取消。第二次在倒计时期间捕获到系统安全中心 AdbInstallActivity：标题“USB安装提示”，PiPocket，“正在通过USB安装此应用，是否继续？”，按钮“继续安装”和带倒计时的“拒绝”，见 tablet-install-observation/installer.json、installer.png、installer.xml。采集后界面已消失，未点击。

**FACT** 第三次针对该已观察提示预先等待；进入系统界面后重新 dump、验证提示和 PiPocket、保存 before-confirm.xml/png，并点击“继续安装”，tablet-install-confirmed/confirm.json 和 confirmation.log。点击后 ADB 仍返回受限错误，debug 包未安装，原前台恢复；没有修改安全设置或勾选“拒绝后下次安装不再提示”。三次各自系统临时传输目录均经范围及哈希校验清理。

**UNKNOWN** 当前证据不能区分按钮点击生效与倒计时竞争、系统或设备策略拒绝等原因。若后续需要用户辅助，应在发起一次新的安装后立即在平板 USB 安装提示上手动点“继续安装”，并同步采集提示与安装结果；若仍被拒，检查设备当前允许安装的设置及管理状态，不绕过管理或关闭全局保护。未安装之前，平板运行、截图、生命周期、内存均未验收。
"""
p.write_text(s,encoding='utf8')
p=out/'CHANGED_FILES.md';s=p.read_text(encoding='utf8')
s += '\n- tablet-case*/、tablet-install-observation/、tablet-install-confirmed/：平板三次安装尝试、系统倒计时提示、正常继续安装点击和失败结果；平板无运行链通过证据。\n'
p.write_text(s,encoding='utf8')
