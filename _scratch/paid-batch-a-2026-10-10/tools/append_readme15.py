import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 15. 第九批（同日，用户「先把平板继续做完」）：A9 余项 + B16（v1.2.21 → v1.2.22）

### 15.1 A9 余项

**组头连续化（FACT）**：新增纯函数 `orderSessionsByWorkspace`（簇顺序 = 各簇内**最新会话**的先后；簇内保持 mtime 降序）。
真机方法：零成本 `/import` 两个夹具，header `cwd` 分别为 `/…/Download`（`dlonly.jsonl`）与 `/…/pi agent/default`（`defonly.jsonl`），
**先 import Download 再 import default** 造出交错 mtime ⇒

| 步 | 结果 |
|---|---|
| 过滤关（默认） | **7 卡 / 2 个组头**：`default`（DEFONLY + 5 条用户会话）→ `Download`（DLONLY）⇒ **不再 `default/Download/default` 三段** ✓ |
| 过滤开 | `当前工作区 6/7`、6 卡、1 个组头 ✓ |

**空态 + 一键出口（FACT）**：

| 步 | 结果 |
|---|---|
| 过滤 ON + 搜 `DLONLY`（只在别的工作区） | 空态 = **`当前工作区下没有匹配「DLONLY」的会话。`** ✓；动作节点 `显示全部工作区` 存在 ✓ |
| 收键盘后点该动作 | 开关文本回到 **`全部工作区`** ✓（过滤被关掉） |
| 收尾 | 探针（DLONLY/DEFONLY）已删；剩 5 条用户会话 ✓ |

**方法学（本轮踩坑，已回写 LESSONS L49）**：uiautomator 给的是 **Flutter 布局坐标**，**软键盘覆盖时点击会落到键盘上**
—— 第一轮点「显示全部工作区」实际敲进了 `y`（查询变成 `DLONLYy`）。安全收键盘法：先 `dumpsys input_method | grep mInputShown=true`
**确认键盘显示**，再发**一次** BACK，并**前后断言 `mCurrentFocus` 仍是 pipocket**（实测 IME 1→0、前台不变）。
ESC（keyevent 111）在本机**无效**。

### 15.2 B16：诊断面扩到对话级失败（方案 A）

**实现**：`prompt` 只记 `_diagSentAt`/`_diagSentType`（**不落**「→」行）；入帧落 ① `success:false` 的 `response`、
② `message_end` 且判据命中失败、③ pi 的 `error` 事件。判据固化为纯函数 **`messageEndFailed(frame)`**（`engine_log.dart`）。

**首版踩坑（v1.2.21，FACT）**：第一版写的是 `'${obj['stopReason']}' == 'error'`（**顶层**），
而失败信息在 **`frame['message']['stopReason']` / `frame['message']['errorMessage']`**（`chat_reducer.dart:543-544` 就是这么读的）
⇒ 黑洞代理造出的**真失败一条帧都没落**（新包 `[diag]` 全是历史 compact 帧，prompt 失败 = 0）。
⇒ 立刻改为读 `message.*` 并加纯函数 + 测试（含「顶层 stopReason 不算」这条断言），出 **v1.2.22 / 211**。

**v1.2.22 真机取证（PASS，零计费）**：诊断帧 ON + `httpProxy=http://127.0.0.1:9` ⇒ 发一条提示词（本地连接失败、provider 收不到）
⇒ 导出诊断包（`diagnostics-2026-10-10T14-43-18-790354.txt`）内容：

```
14:42:49 [diag ←] t=... type=message_end frame={"type":"message_end","message":{"role":"assistant","content":[],
  "api":"openai-completions","provider":"deepseek","model":"deepseek-v4-pro",
  "usage":{"input":0,"output":0,...,"total":0},"stopReason":"error","timestamp":1791614569186,
  "errorMessage":"Connection error.","thinkingLevel":"off"}}
```
（同轮共 **4 条** `message_end` 失败帧，14:42:49–14:43:03；`usage` 全 0 ⇒ 该路径零计费）

**日志量评估（FACT）**：新包总 429 行，`[diag]` 40 行 = **历史 36 + 本轮 4**（一次尝试一行）⇒ 正常对话**零新增**；
**脱敏**沿用（同包历史 429 帧可见 `org-***` / `ak-fcqu***` 掩码）✓。

### 15.3 设备还原（FACT）

探针会话全删（DLONLY/DEFONLY + 三条 `reply` 失败探针 —— 注：`input text` 的空格在本轮布局下被截断，探针标题只剩 `reply`）；
`httpProxy` 回读 `默认`；诊断帧开关回 **false**（自动压缩/自动重试仍 true）；引擎运行中；自动旋转 `accel=1`；前台 = PiPocket。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §15 appended')
