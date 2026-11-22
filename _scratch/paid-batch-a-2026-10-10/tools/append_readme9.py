import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 9. 第三批（同日）：B4 修复（v1.2.17 / 206）+ 批次 C 端到端（codemode / tool_search）

### 9.1 B4：中止类错误不再落兜底（用户拍板「现在就修」）

- **根因（FACT）**：`chat_reducer.friendlyError()` 的分支表**没有 abort/取消类** ⇒ 中止落到最后 `else` 的兜底 `请求失败。`
  （v1.2.16 真机：标题 `⚠ 已中止` ✓ / 正文兜底 ✗ / 明细 `原始错误：Request was aborted`）。
- **修复**：在网络分支之后、兜底之前加 abort/取消分支（`aborted`/`cancelled`/`canceled`/`terminated`/`已中止`/`已取消`），
  正文 =「**已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。**」；`friendly_error_test` **+16 断言** ⇒ 逻辑测试 **35/35**。
- **真机验证（FACT，v1.2.17）**：同样流程再中止一次 ⇒ 错误卡 `⚠ 已中止` + 上述正文 + `原始错误：Request was aborted`；
  **不再出现 `请求失败。`**（`shots/pb6_02_aborted.png`；会话费用 `$0.00`）。

### 9.2 批次 C：codemode / tool_search 端到端（花费 <$0.01）

方法：设置 → 内置工具，按**行主序**开启 `codemode`（第 5 行左 `(1865,728)`）与 `tool_search`（第 5 行右 `(2980,728)`）
⇒ 开关快照 `[T,T,T,T,T,F,F,F,F,F]` → `[T,T,T,T,T,F,F,F,T,T]`（grep/find/ls 仍关 ✓）→ **重启引擎**。

| 项 | 结果 | 证据 |
|---|---|---|
| **codemode** | 工具卡 `codemode` + **`执行成功 · 0.0s ✓`** + **入参条** `{ "code": "return await tools.bash({ command: \\"echo CODEOK\\", timeout: null });" }` + 输出 **`CODEOK`**；统计条 `1 轮 · 2 步 · 68 tok/s · 5.2k tok` | `shots/pc2_01_codemode.png` |
| **tool_search** | 工具卡 + **`执行成功 · 0.0s ✓`** + 真实回执「No matching tools found. The bash tool is already loaded …, so tool_search has nothing new to return…」 | `shots/pc2_02_toolsearch.png` |

**还原（FACT）**：两开关回 `F`、引擎重启 ✓。

### 9.3 事故与方法学（已回写 LESSONS L47）

- **FACT（事故）**：`httpIdleTimeoutMs` 超时样本定位失败后，脚本**在 App 未到前台**时继续按坐标点击 ⇒ **误开微信**（第三方 App）。
  处置：`am force-stop com.tencent.mm`（不进入其界面）+ 重新拉起 PiPocket；**复核「HTTP 空闲超时」仍为默认值（未被改动）**。
- **规则（L47）**：`fresh_app()` 后**必须断言 `mCurrentFocus` 含目标包名**；定位失败要**硬失败**不要继续点；
  误触第三方 App 立即 `force-stop` 并复核设置项；桌面图标区永不作为点击目标。

### 9.4 仍未做（不计 PASS）

`httpIdleTimeoutMs` 真实超时样本；steer / followUp 真机抽样；中止后已流出正文的「已中断」标记；批次 D（MCP HTTP / 导出与会话操作逐项）；非付费项（A9 等）。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §9 appended')
