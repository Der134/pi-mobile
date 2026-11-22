# F2（ISSUE-082）真机证据 — MCP 暴露管理直读写 `pihome/mcp.json`

> 环境：Xiaomi Pad 7S Pro `02888C1205441540`（2136×3200 @400dpi，font_scale 钉 1.0）；
> 装机 **v1.2.1 / 190**（覆盖安装，数据保留：引擎就绪 `deepseek-v4-pro`）；
> 产物 `pipocket-v1.2.1-arm64-release.apk` **72,229,526 B** sha256 `CB074D30…086B7B`（与 v1.2.0 `28502D28…68A238` 不同）。

## 1. 链路与结论（FACT）

| # | 步骤 | 证据 | 结论 |
|---|---|---|---|
| 1 | 起始态：MCP 页无服务器 | `c_mcp.png`（`未配置 MCP 服务器`） | 从零构造，无历史残留干扰 |
| 2 | UI 新增 HTTP 服务器 `f2probe`（URL `https://example.com/mcp`，exposure 默认 `direct`） | `d_added.png`（卡片 `暴露策略: direct`） | 既有新增通道可用 |
| 3 | 点「暴露策略」行 → 抽屉：服务器级改 **deferred** + 工具级覆盖 `special_tool = hidden` | `e_sheet.png`、`h_after_add.png`（`special_tool` / `hidden` 行已入列） | F2 新增 UI 可达（抽屉 + 覆盖编辑器） |
| 4 | 保存（直写 mcp.json）→ 自动重启引擎 → 重载 | `i_saved.png`、`j_card.png`（卡片 `暴露策略: deferred · 工具级覆盖 ×1`） | **写入生效**：卡片值 = 文件回读值 |
| 5 | **pi 自身配置加载器回读**（诊断区 CLI 原文） | `k_diag.png` | `"exposure": "deferred"` + `"errors": []` ⇒ **文件合法且被 pi 采信**（独立判据：pi `loadMcpConfig` 校验） |
| 6 | 重开抽屉（引擎重启 + 页面重载后的**新一次文件读**） | `l_sheet2.png`、`ui20` | `server = deferred`、`special_tool = hidden` **持久**；`保存`按钮 `clickable="false"`（未变 ⇒ `_dirty` 判据正确） |
| 7 | 清理：删除探针服务器 | `m_clean.png`（回到 `未配置 MCP 服务器`） | 设备状态还原（**未留污染**） |

**步骤 5 的原文（`k_diag.png` 逐字）**：

```json
{ "servers": [ { "name": "f2probe", "scope": "global",
  "source": "/data/user/0/com.pipocket.pipoc/files/pihome/mcp.json",
  "enabled": true, "exposure": "deferred", "transport": "https://example.com/mcp",
  "state": "failed", "tools": [], "error": "MCP HTTP request failed with status 405: …" } ],
  "errors": [] }
(退出码 1，耗时 0s)
```

- **判读**：`exposure` = 我们写入的值 ⇒ 写盘格式/字段位置正确；`errors: []` ⇒ **含 `toolExposure` 在内整份文件通过 pi 校验**
  （非法值会让该服务器被跳过并进 `errors`，`core/mcp-servers.js:149-158` + `config.js:83-87`）；
  退出码 1 是 `state: failed`（example.com 返回 405）导致，**不是配置错误**（`errors` 为空即证）。
- **没被证到的**（如实）：`toolExposure` 的**生效**暴露（`pi mcp list --json` 的 `toolExposure` 是从「已连接工具的
  生效暴露」反推的，本机无可用 MCP 端点 ⇒ 不输出）。见 ISSUE-082 §6。

## 2. 整页健康度（非白比，判据沿用 LESSONS L25：每 3 像素采样、r/g/b 任一 <244 记非白）

| 截图 | 字节 | 非白比 | sha256 前 16 |
|---|---|---|---|
| `a_launch.png`（启动态） | 172,425 | 0.9995 | `fb62236e7bb24134` |
| `b_mcp.png`（设置页 MCP 组） | 665,232 | 0.5721 | `d6128fbb0bd9a600` |
| `c_mcp.png`（MCP 页空态） | 110,966 | 0.9676 | `4de5262018c7498e` |
| `d_added.png`（新增后卡片 `direct`） | 175,407 | 0.8613 | `2c0a45aa4827d4d9` |
| `e_sheet.png`（暴露抽屉） | 253,103 | 0.9782 | `fc2dc8bf476588b7` |
| `h_after_add.png`（覆盖已入列） | 241,110 | 0.9787 | `bfb954b42ec2ba37` |
| `i_saved.png`（保存瞬间） | 314,093 | 0.8616 | `382547bbdba66535` |
| `j_card.png`（**deferred · 覆盖 ×1**） | 180,383 | 0.8616 | `674690bbc93e4ee4` |
| `k_diag.png`（**CLI 原文**） | 402,579 | 0.8556 | `cb1bfb3b7e1498df` |
| `l_sheet2.png`（**持久回读**） | 449,788 | 0.9778 | `a3a1884dbb5c82e8` |
| `m_clean.png`（清理后） | 158,389 | 0.9672 | `e8592e023d77deec` |

复算脚本 `metrics.py`（本目录）；全部 ≫ 0（无「整页空白」）。

## 3. 过程中的坑（可复用）

1. **`uiautomator dump` 与截图的坐标会因 IME 显隐而错位**：对话框 dump 报 `[703,984]…`，截图实测在 y≈1300
   ⇒ 按 dump 坐标点「添加」**连点两次无效**；改用**截图量测**（preview × 2136/1047 ≈ 2.04）后一次命中。
   纪律：**有软键盘参与时，dump 坐标必须与截图互校**（与 MEMORY §6「每次点击前重新 dump」互补而非替代）。
2. `input text` 本次**未被拼音化**：`f2probe`、`https://example.com/mcp`、`special_tool` 均逐字命中
   （HyperOS 16 + `font_scale 1.0`；与 MEMORY §6 的旧记录「会被合成中文」不同，**旧记录应标时点**）。
3. 该 HTTP 服务器为 `state: failed`（405），但**配置面读写完全可验** —— 改暴露策略不需要可用端点。

## 4. 本目录文件

- 截图 11 张（上表）+ `metrics.py`（非白比/哈希复算）
- `ui1..ui22.xml`：各步 `uiautomator dump`（含步 6 抽屉 `ui20.xml`、删除确认 `ui21.xml`）
