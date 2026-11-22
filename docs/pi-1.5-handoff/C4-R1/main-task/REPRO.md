# 复跑

**FACT**：全部测试使用隔离假配置，固定输入清单见 `INPUTS.json`。原始基线是 C3-R4 的 App 源、C3 固定 npm 归档及 W3 pi 1.5.0 资产；不读取用户 auth，不安装新依赖。

1. 在系统 TEMP 新建 `pipocket-C4-main-<unique>`，下建 `runtime/`。将 `docs/pi-1.5-handoff/C3/fixed-npm.tgz` 解到 runtime，得到 npm/；将 `W3/candidate/app/assets/engine/pi.tgz` 解到 runtime，得到 pi-apk/。先比对 `INPUTS.json` 的完整 SHA。
2. 在工作区根运行 `python docs/pi-1.5-handoff/C4-R1/main-task/apply-powerline.py <temp-root>`。脚本严格核对原 index SHA，再应用一份本地适配。最终 index 必须为 `006a9b6da807aac71443d00f8a7ba08b281fbc9363374301f8afe5883c7e8f51`；也可在空目录保存原 index 后用 `powerline-rpc.patch`，按 `patch-verification.json` 执行 check/apply。
3. 运行 `python run-final-checks.py <temp-root> <existing-node.exe> <existing-dart.exe>`，脚本逐项设置 W4_ROOT/W4_CLI/W4_NODE/C4_DART/TMPDIR 并使用真实 pi RPC。源文件不得漂移；每一步日志保存在 temp-root/logs/。实际 SettingsManager 实例和 App 页面验证不包含在此脚本内。
4. 对坏 JSON 的单项补跑用 `python run-settings-final.py <temp-root> <node.exe> <dart.exe>`。原文 SHA、hex 与写入/扩展后/App 后时刻在 settingscase/logs/result.json；App 委托被拒绝时退出 255，外层用例成功退出 0。
5. 设置 W4_ROOT 为 temp-root、W4_CLI 为 runtime/pi-apk/dist/cli.js、W4_NODE 为既有 node.exe、TMPDIR 为 temp-root/tmp，运行 `node replay-web.mjs`（保留默认 SSRF 拒绝）、`node replay-web.mjs --allow-fake-ip`（本机 fake-IP 条件；example.com 的短脚本页拒绝原样保留）、`node replay-web.mjs --allow-fake-ip --iana`（公开 IANA 样本）。这仅改隔离 web-search.json；`--allow-fake-ip` 只在主机确有该 DNS 现象时使用，不属于产品默认策略。
6. 跨进程红例：准备 temp-root/race/agent、cwd、home、logs，隔离 settings 配好最终扩展、packages=[]、powerline.placement=below；W4_ROOT 改为 race 子目录，其余 W4_CLI/W4_NODE 指向原 runtime。运行 `dart run replay-settings-race.dart <race-root> <node.exe> <absolute-write-powerline-once.mjs>`。预期仍退出 1，表示真实未修复的丢更新被复现；不能称配置协调通过。
7. 红例原包复现应在另一个新 TEMP 目录解包同一固定 npm，先不应用适配，运行 `node replay-powerline.mjs before`，预期退出 1、0 个对话框。不要把红例目录改成正式候选目录或覆盖用户配置。
8. 设备只用 `DEVICE-FIXTURE.md` 中的独立 debug 空 agent；系统拒绝/用户取消安装时停止，不更换工具重试。宿主测试不替代手机/平板结果。
9. 把该轮原始日志、输入/产物 SHA、修前/后源码与包归档到本轮范围；复核独占 TEMP 根解析后仍在系统 TEMP 下、没有该根启动的遗留进程，才删除该根。旧审批拒绝目录、其他 worker 临时根和用户配置保持原状。
