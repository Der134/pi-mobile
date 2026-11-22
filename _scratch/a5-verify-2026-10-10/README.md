# A5 真机证据 — 会话类 RPC 成功位校验（ISSUE-075 同族）修复（2026-10-10）

> 环境：平板 Xiaomi Pad 7S Pro `02888C1205441540`；装机 **v1.2.7 / 196**（本项交付）。
> 本项**零模型调用**（纯本地 RPC 失败路径）。

## 1. 缺陷（原状，FACT）

`EngineService.rpc()` 对**任何 response 帧都正常返回** ⇒ 不看 `r['success']` 的方法会把失败当成功：

| 方法 | 原来的坏行为 |
|---|---|
| `exportHtml` | 失败仍返回路径 ⇒ 页面弹「已导出：…」而**文件不存在**（假成功） |
| `cloneSession` | 失败仍 `_syncSessionFile()` + `sessionChanged++` ⇒ 弹「已克隆为新会话」而**没有新会话** |
| `forkFrom` | 同上 ⇒ 「已分叉到新会话」而**没分叉** |
| `renameCurrent` | pi 对空名回 `success:false` ⇒ 弹「已重命名」而**名字没变** |
| `forkPoints` | 失败返回空表 ⇒ UI 说「没有可分叉的用户消息」（**把失败说成"没有"**） |

## 2. 改动（FACT，`app/lib/session_manager.dart`）

每个方法把回执接住并走同口径守卫（`_ensureRpcOk(r, <type>)` ⇒ 内部 `_rpcSucceeded` = `r['success'] == true`，失败抛 `RpcException`）：
`export_html` / `get_fork_messages` / `fork` / `clone` / `set_session_name`。
顺序要求：**先校验、后副作用**（`_syncSessionFile()`/`sessionChanged++` 都在校验之后）。

**可见性（FACT）**：上述方法在各调用点**本来就有** `catch` + `_toast` / `showSnackBar`
（`sessions_page.dart`、`chat_page.dart`、`ui/engine_page.dart`）⇒ 抛异常即变成用户可见反馈，无需改 UI。

## 3. 闸门（FACT）

```
dart analyze   → No issues found!                                  ✅
逻辑测试       → 30/30 文件全绿                                     ✅
  └ rpc_result_guard_test 新增 19 条源码契约断言（含 4 个方法 + forkPoints + 各调用点 toast 文本）
构建           → 单包 √ Built app-release.apk (68.9MB)              ✅
产物           → pipocket-v1.2.7-arm64-release.apk 72,280,498 B
                 sha256 6CE5DA196691C0A603C603B2BA49D42DD668E4F90D36A04A4798E4F768B839AE
                 （双次读取一致 + zipfile.testzip() 通过，440 条目 ⇒ AGENTS §5.2）
装机           → 平板 Success；versionName=1.2.7 / versionCode=196  ✅
```

## 4. 真机失败路径验证（FACT，两条）

做法：**停引擎**（引擎页「停止引擎」）后触发操作 ⇒ 制造真实 RPC 失败。

| 操作 | 现象 | 截图（非白比） |
|---|---|---|
| 会话长按 → **克隆** | snackbar **「克隆失败：引擎未运行」**（原来会弹「已克隆为新会话」） | `a_clone_fail_3s.png`（0.7413） |
| 会话长按 → **导出 HTML** | snackbar **「导出失败：引擎未运行」**（原来会弹「已导出：…」） | `c_export_fail.png`（0.7413） |

- 复拍 `b_clone_fail_23s.png`（0.7413）用于确认提示为**短时 snackbar**（23 秒后已消失 ⇒ 与「toast 生命周期」一致）；
- 验证后**引擎已恢复运行**（引擎页复检显示「停止引擎」按钮）。

## 5. 局限与残余（如实，不计 PASS）

- **UNKNOWN**：本机验证的是「**引擎未运行**」这条失败路径；「引擎运行中 pi 回 `success:false`」的样本**未构造**
  （需要伪造非法 entryId / 让 `export_html` 写入不可写路径等）。⇒ `success:false` 分支的**运行时**行为由
  源码契约断言 + `_rpcSucceeded` 单元语义（既有断言）覆盖，真机样本仍缺。
- **FACT（本项未做，避免范围蔓延）**：`fork`/`clone`/`new_session` 的回执里可能带 `cancelled: true`（pi 侧取消语义），
  当前仍**不区分**（`success:true` + `cancelled:true` 会被当成成功）—— 已记入 TODO 残余，不在 A5 范围内。
- 契约测试的固有局限（文件头已声明）：**断言源码结构，不覆盖运行时行为**（`session_manager.dart` 依赖 flutter，
  本机纯 dart VM 无法 import）。

## 6. 本目录文件

- 截图 3 张 + `metrics.py`（非白比/哈希）
- `ui1..ui9.xml`：各步 dump（引擎页停止前/后、会话菜单五项、失败后的页面状态、引擎恢复）
