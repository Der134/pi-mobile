import io

p = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## 12. 第六批（同日）：steer / followUp 真机抽样（≈$0.004；无代码改动）

**当前模式（FACT，设置 → 消息队列）**：`steeringMode = one-at-a-time`、`followUpMode = one-at-a-time`、
`流式中发送（记忆）= 每次询问`（首次选择后记住，可改回每次询问）。

**弹层文案（FACT，流式中发第二条消息时）**：

| 元素 | 文案 |
|---|---|
| 标题 | `当前正在生成回复` |
| 说明 | `选择这条消息如何进入对话。该选择会被记住，用于后续流式期间的发送。` |
| 选项 A | **`同轮换口 steer（推荐）`** —— `立即打断当前生成，把新指令并入本轮，模型以新方向继续回答。` |
| 选项 B | **`排队下一轮 followUp`** —— `本轮回答完整结束后再执行，多用于补充需求不打断输出。` |
| 动作 | `取消` / **`确认发送`** |

> 踩坑（LESSONS 同族）：**选完选项还必须点「确认发送」**——本轮第一次抽样只点了选项，弹层不关、消息没发（`ps2.txt` 留证）。

**steer 流程（PASS，真实调用）**：新会话 → 长输出提示词 → 流式中（3s）发 `reply with exactly STEEROK` → 选 steer → `确认发送`
⇒ transcript 出现 `reply with exactly STEEROK` 与 **`STEEROK`**（模型按新方向继续）；统计条 **`2 轮 · 2 步 · 53 tok/s · 11.4k tok · 缓存命中 98.8%`**（`shots/ps3_01_steer.png`）。

**followUp 流程（PASS，真实调用）**：同样流程选 `排队下一轮 followUp` → `确认发送`
⇒ **4 秒后（长文仍在生成）未出现 `FOLLOWOK`**（正确排队）→ **40 秒后（本轮结束）** transcript 出现 `reply with exactly FOLLOWOK` 与 **`FOLLOWOK`**；
统计条 `2 轮 · 2 步 · 9.2k tok · 缓存 99.7%`（`shots/ps3_02_queued.png`、`shots/ps3_03_followup_done.png`）。

**花费**：4 次真实调用（2 次长输出 + 2 次极小）⇒ **≈$0.004**（上界 $0.01）。**累计 ≈$0.04 / 上限 $0.10**。

**清理（FACT）**：两个探针会话已删除，**剩 5 个全部是用户自己的会话**；`/sdcard` 无夹具；引擎运行中。

**不可达（FACT，登记）**：**手机侧装机复测（OPPO PMA110 / `3B1647011PA00000`）本次做不了** —— `adb devices` 仅挂平板
`02888C1205441540`，手机未连接；待接入后执行（零成本）。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('README §12 appended')
