# C4 隔离设备夹具

**FACT**：包版本固定 pi-powerline-footer 0.22.0；适配 zip 和 index 完整 SHA 见 `package-binding.json`。它的运行时外部导入只依赖 pi 引擎已有的三个 `@earendil-works` 别名；内部 `.ts` 完整放在 zip 中。固定 pi 1.5.0 引擎装载该包的宿主证据见 `raw/powerline/after-raw.json`。这不是 Android 装载成功的证据。

1. 仅使用 C4 独立 debug 应用和独立空 agent，不对正式 App 安装或写配置。确认实际 debug 包名、agent 路径、cwd；按项目规则核对前台包名和截图尺寸，每点击前 dump，禁系统 BACK。
2. 将 `pi-powerline-footer-0.22.0-C4-rpc.zip` 解包，放到该 debug agent 的 `npm/node_modules/pi-powerline-footer/`。引擎使用已绑定的 1.5.0；不要为此安装 npm 新版本或增加依赖。
3. 在宿主运行 `python prepare-device-fixture.py <device-agent-absolute-path> <device-cwd-absolute-path>`。它只在系统 TEMP 新建三个假配置；输出目录含 `SHA256.json`。把该目录中 `agent/` 的内容部署到上一步的**空** debug agent。没有 auth/models/mcp 文件，也不需要模型凭证。
4. 启动引擎，复读命令表 `/queue`、`/stash-history`、`/powerline` 的 `sourceInfo.path` 为上述包；保存真实帧。引擎页应显示 `powerline-status` 和 `powerline-queue-preview` 两个字符串 widget，内容来自扩展本身。
5. 聊天页 `/queue` → 选 `probe-C4-queue` → `Edit in prompt`；断言输入框恰为 `probe-C4-queued-text`，不发送。清空该草稿，再 `/stash-history` → `Stashed prompts` → 第一条 → `Insert`；断言输入框为 `probe-C4-stashed-text`，不发送。用应用内导航离开/重进，输入新草稿，旧帧不应再覆盖它。每阶段保存截图、语义树、原始帧和队列文件复读。
6. 取消队列选择不应发 editorText 或清条目。会话切换测试改用 `target: current-session` 且 `source.sessionId` 必须取实际 `get_state`；全局条目本来跨会话共享，不应以“仍显示”判失败。宿主实跑对应证据见 `raw/powerline/queue-boundary-*`。
7. 结束停止 debug 引擎，删除本轮假配置/包或卸载本轮 debug 应用；复读无 `probe-C4` 配置和前台基线。宿主生成的夹具目录必须先归档本轮证据、核验路径范围后清理。不能把正式用户配置作基线覆盖。

**UNKNOWN**：设备包名、真实路径、部署、页面、字段写回/复读及清理结果由设备执行者记录；本说明只提供复跑步骤，不替代设备证据。
