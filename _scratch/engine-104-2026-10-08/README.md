# engine-104-2026-10-08 — ISSUE-079（pi 1.0.4 换代）+ ISSUE-080（MCP UI 首版）真机证据

> 设备：Xiaomi Pad 7S Pro / serial `02888C1205441540`（平板横屏四栏）。
> 版本：**v1.1.12 / 124**（pipoc sha256 `5923c317…c404d`；交付记录 `pipocket/releases/VERSIONS-v1.1.12.md`）。
> 纪律：本目录只增不删；结论外迁 `pipocket/docs/acceptance.md` §13、`pipocket/docs/progress.md` phase-88、根 `CHANGELOG.md`。

## 关键证据（复核 = 本次会话用 read_image 看过）

| 文件 | 内容 | 复核 |
|---|---|---|
| `02_engine_page.png` | 换装前：横幅「设备 assetVersion 6 / 内嵌 7」+ 引擎页 | ✅ |
| `11_reinstall2.png` / `12_last_crop.png` | 「重装引擎资产」进行中（已解压 N 文件）→ 横幅消失（marker=7） | ✅ |
| `14_ver_line.png` | **关于卡实时探测逐字 `pi 1.0.4`**（内嵌 node 跑 `pi --version`） | ✅ |
| `09_chat_crop.png` | 1.0.4 真机 prompt 往返：`reply with exactly: ok104.` → `ok104.` | ✅ |
| `20_small.png` | **bash 工具卡**：`{ "command": "echo hello-pocket-99" }` + ✓ + 「The output was hello-pocket-99.」 | ✅ |
| `24_crop.png` | 设置页新增「MCP 服务器」组 + 管理入口 | ✅ |
| `25_crop.png` | MCP 页首屏：提示、新增 stdio/HTTP、空列表、项目级只读、CLI 原文（`pi mcp list --json` 退出码 0） | ✅ |
| `26_crop.png` | 新增 stdio 对话框（名称/命令/参数/暴露模式/描述） | ✅ |
| `34_crop.png` | **UI 新增成功**：`demo-ui`（stdio `/system/bin/sh`）卡片显示 `codemode / 全局 / failed` + 原始错误 | ✅ |
| `35_crop.png` | 删除确认对话框 | ✅ |
| `36_crop.png` | **UI 删除成功**：回到空列表，设备无残留 | ✅ |

其余 `03–08`、`13`、`15–23`、`27–33` 为过程帧（坐标标定/中间态），按需查阅；`ui_chat.xml`/`ui_dialog.xml` 为对应 uiautomator dump。

## 过程坑（自动化，值得复用）

1. **`adb shell input text` 会弹 IME** ⇒ 对话框整体上移：字段坐标必须取「键盘态」那一版（名称 ≈ y724→361，
   第二字段 ≈ y506，保存 ≈ (2017,787)）。
2. **`input keyevent 4`（返回）与 `111`（ESC）会直接关掉对话框并丢输入** —— 不要用它收键盘。
3. **MCP 页 `list` 会真连服务器**：断连 server 要等 ~60s 超时，卡片与日志才刷新（页面期间 `_busy=true`，按钮置灰）。
4. 引擎页「pi 版本」读的是 **manifest 期望值**（`_loadManifest`），不是运行中引擎的版本 —— 判断换代是否真的生效
   必须看**设置「关于」卡的实时 `pi --version`**。
