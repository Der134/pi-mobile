# F3（ISSUE-083）真机证据 — 会话命令面补齐 `/import` + `/tree`

> 环境：Xiaomi Pad 7S Pro `02888C1205441540`（2136×3200 @400dpi，font_scale 1.0）；
> 装机 **v1.2.2 / 191**（覆盖安装，数据保留）；
> 产物 `pipocket-v1.2.2-arm64-release.apk` **72,237,550 B** sha256 `5486018E…818874`（与 v1.2.1 `CB074D30…086B7B` 不同）。
> 两条命令都是**本地命令 → 零模型调用**（截图里 `$0.00` 全程未变）。

## 1. 链路与结论（FACT）

| # | 步骤 | 证据 | 结论 |
|---|---|---|---|
| 1 | 空会话执行 `/tree` | `a_tree_empty.png` | 真实 `get_tree` 载荷解析正常：条目 2 / 端点 1 / 分叉点 0 / 当前分支 2 ✅ |
| 2 | `/import /sdcard/Download/f3probe.jsonl`（手工构造的 3 条消息、含一处分叉） | `d_import.png` | **导入成功并切换**：标题=首条用户消息、头 `3 条`、`$0.00`；回执含会话 id / 工作区 / 落位路径 `/data/user/0/com.pipocket.pipoc/files/pihome/sessions/--storage-emulated-0-pi-agent-default--/f3probe.jsonl` ✅ |
| 3 | 导入后再次 `/tree` | `e_tree_fork.png` | **条目 4 / 分支端点 2 / 分叉点 1 / 当前分支 3 / 旁支 1** ✅（比 fixture 多 1 条：pi 切会话时追加了 1 条非消息条目——与步骤 1「空会话也有 2 条条目」互相印证） |
| 4 | 导入**不存在**的文件 | `f_import_fail.png` | `✘ 导入失败：文件不存在：…`（可读回执，不静默）✅ |
| 5 | 导入**跨工作区**会话（`header.cwd=/storage/emulated/0/Download`） | `h2_cross_ws.png` | 头部路径 → `…/0/Download`，回执含「工作区：/storage/emulated/0/Download**（已同步）**」⇒ 工作区链路（§5.1）未漂移 ✅ |
| 6 | 会话列表可见性 | `g_sessions.png` | 导入的会话出现在列表顶部并置为当前（`今天 21:44 · 3 条`）✅ |
| 7 | 清理 | `i_clean.png` + dump | 两个探针会话已删除（页面 `F3 ` 命中 0）、`/sdcard/Download/f3probe*.jsonl` 已删、工作区已 `/cd` 切回 `pi agent/default` ✅ |

**步骤 1 与 3 的原文**（截图逐字）：

```
会话树概览（只读，零模型调用）：
  • 在册条目：2 条（含所有分支）
  • 分支端点：1 个；分叉点：0 个
  • 当前分支（根→当前叶）：2 条
  • 当前位置：当前分支之外没有其它条目
还没有分支。长按任意用户消息 →「分叉」可以开一条新分支。
说明：TUI 的 `/tree` 就地切分支走 pi 内部 API（`navigateTree`），该 API 只对扩展开放、不在 RPC 命令表里
     ⇒ App 侧只能「只读概览 + fork 新建分支」（ISSUE-083 §4）。
```

```
会话树概览（只读，零模型调用）：
  • 在册条目：4 条（含所有分支）
  • 分支端点：2 个；分叉点：1 个
  • 当前分支（根→当前叶）：3 条
  • 当前位置：当前分支之外还有 1 条其它分支的条目
切分支：长按聊天里的用户消息 →「分叉」（RPC fork 会**另存为新会话文件**并切过去）。
```

## 2. 测试 fixture（可复现）

`f3probe.jsonl`（3 条消息，`f3a` 下挂 `f3b`/`f3c` 形成分叉；header `cwd` = `pi agent/default`）与
`f3probe2.jsonl`（1 条消息，header `cwd` = `/storage/emulated/0/Download`，用于跨工作区用例）。
推送：`adb -s <serial> push f3probe.jsonl /sdcard/Download/`。

## 3. 整页健康度（非白比，判据沿用 LESSONS L25）

| 截图 | 字节 | 非白比 | sha256 前 16 |
|---|---|---|---|
| `a_tree_empty.png`（空会话 /tree） | 279,372 | 0.9995 | `cab93939e2c3eff6` |
| `d_import.png`（**导入成功 + 全链路**） | 527,431 | 0.9979 | `3136e486fb21be1c` |
| `e_tree_fork.png`（**分叉会话 /tree**） | 669,478 | 0.9979 | `c3cdc68eaff974eb` |
| `f_import_fail.png`（失败闭合） | 669,392 | 0.9986 | `a14d3eb57fbc2d5b` |
| `g_sessions.png`（列表可见） | 335,644 | 0.7756 | `a9569eb27fa8b0dd` |
| `h2_cross_ws.png`（**跨工作区同步**） | 698,156 | 0.9995 | `c3193772dd4f40d0` |
| `i_clean.png`（清理后） | 292,569 | 0.7755 | `8ef097db93b09218` |

复算脚本 `metrics.py`（本目录）；全部 ≫ 0（无整页空白）。
（`b_typed.png` / `c_import.png` / `h_cross_ws.png` 为中间态：分别证明「第一次 `input text` 未转义空格 ⇒ 只打进 `/import`」、
「仅 `/import` ⇒ 打印用法」、以及「平板误用手机底部导航坐标 ⇒ 停在会话页」。）

## 4. 过程中的坑（可复用）

1. **`adb shell input text` 的空格必须写 `%s`**：`input text '/import /sdcard/…'` 只打进了 `/import`
   （空格被 shell 当作参数分隔）⇒ 实测回执是「用法：…」（空参数分支）。分三段 `input text` 拼即可。
2. **平板导航是左侧 rail（x≈95），不是手机底部导航**：按手机坐标 `(900,2924)` 点「聊天」无效，App 停在会话页。
   点按坐标必须按当前机型布局取（竖屏 rail：引擎 322 / 会话 472 / 聊天 622 / 设置 772）。
3. `input keyevent 66`（Enter）**可用作发送**（与输入框下方提示「Enter 发送」一致），无需找发送按钮坐标。

## 5. 本目录文件

- 截图 11 张（§3 表；其余为中间态）+ `metrics.py`
- `f3probe.jsonl` / `f3probe2.jsonl`：手工构造的导入 fixture（**同源事实**：入口格式取自
  `core/session-manager.js` 的 `appendMessage`：`{type:"message", id, parentId, timestamp, message}`）
- `ui1..ui16.xml`：各步 `uiautomator dump`（含分叉会话 /tree 文案 `ui5.xml`、删除确认 `ui14/ui15.xml`）
