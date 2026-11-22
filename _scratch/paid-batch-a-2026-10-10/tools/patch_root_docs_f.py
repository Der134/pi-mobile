import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True
entry = '''### 2026-10-10（五十八期）— **steer / followUp 真机抽样**（≈$0.004；无代码改动 ⇒ 无版本变更）

**用户指令**：「都做」⇒ 目标 ① 的顺带项（steer / followUp 抽样）。

1. **当前模式（FACT）**：设置 → 消息队列：`steeringMode = one-at-a-time`、`followUpMode = one-at-a-time`、
   `流式中发送（记忆）= 每次询问`（首次选择后记住）。
2. **弹层文案（FACT）**：流式中发第二条消息 ⇒「**当前正在生成回复**」+「选择这条消息如何进入对话。该选择会被记住…」+
   **同轮换口 steer（推荐）**「立即打断当前生成，把新指令并入本轮，模型以新方向继续回答。」+
   **排队下一轮 followUp**「本轮回答完整结束后再执行，多用于补充需求不打断输出。」+ `取消` / `确认发送`。
   （踩坑：选完选项**还必须点「确认发送」**，否则弹层不关、什么都没发——本轮第一次抽样即为此卡住。）
3. **steer 流程（PASS，真实调用）**：长输出流式中发 `reply with exactly STEEROK` → 选 steer → `确认发送`
   ⇒ transcript 出现 `reply with exactly STEEROK` 与 **`STEEROK`**（模型按新方向继续），统计条 `2 轮 · 2 步 · 53 tok/s · 11.4k tok · 缓存 98.8%`。
4. **followUp 流程（PASS，真实调用）**：同样流程选 `排队下一轮 followUp` → `确认发送` ⇒ **4 秒后（长文仍在生成）未出现 FOLLOWOK**（正确排队）→
   40 秒后（本轮结束）执行 ⇒ transcript 出现 `reply with exactly FOLLOWOK` 与 **`FOLLOWOK`**；统计条 `2 轮 · 2 步 · 9.2k tok · 缓存 99.7%`。
5. **花费**：本轮 4 次真实调用（2 次长输出 + 2 次极小）⇒ **≈$0.004**（保守上界 $0.01）；累计 **≈$0.04 / 上限 $0.10**。
6. **设备还原（FACT）**：两个探针会话已删除，**剩 5 个全是用户自己的会话**；`/sdcard` 无夹具；引擎运行中。
7. **不可达项（FACT，登记）**：**手机侧装机复测（OPPO PMA110 / `3B1647011PA00000`）本次无法做**——
   `adb devices` 仅挂平板 `02888C1205441540`，手机未连接 ⇒ 待设备接入后执行（零成本）。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十七期）', entry + '### 2026-10-10（五十七期）', 'CHANGELOG 五十八期')

# TODO：新增 B22（steer/followUp 已验）+ 手机装机不可达
ok &= sub('TODO.md', '- **B21**（2026-10-10）真实 provider 的失败态与中止映射：',
          '- **B22**（2026-10-10）**steer / followUp 流式中发送语义**：✅ **已真机验证（2026-10-10 五十八期，≈$0.004）** ——\n'
          '  当前模式 `steeringMode/followUpMode = one-at-a-time` + `流式中发送（记忆）= 每次询问`；流式中发第二条 ⇒ 弹层\n'
          '  「当前正在生成回复 · 同轮换口 steer（推荐）／排队下一轮 followUp／取消／**确认发送**」（**选完必须点确认发送**）；\n'
          '  **steer** = 立即并入本轮（回复 `STEEROK`，`2 轮 · 2 步 · 11.4k tok`）；**followUp** = 排队，4s 时未出现、40s 后（本轮结束）执行为 `FOLLOWOK`。残余：`one-at-a-time` 之外的模式组合未逐一手工验。\n'
          '- **B21**（2026-10-10）真实 provider 的失败态与中止映射：',
          'TODO B22')

ok &= sub('TODO.md', '### C8 手机侧端到端复测',
          '### C8 手机侧端到端复测 【⛔ 本轮不可达（2026-10-10 五十八期）：`adb devices` 仅挂平板，手机 `3B1647011PA00000` 未连接】',
          'TODO C8 标题')

# MEMORY：反馈语义
ok &= sub('MEMORY.md', '- **MCP 添加/验证口径**（2026-10-10 批次 D 实测，零成本）：',
          '- **流式中发送 = steer / followUp 二选一**（2026-10-10 五十八期实测）：`steeringMode` = one-at-a-time 时弹层询问——\n'
          '  **steer**「立即打断当前生成，把新指令并入本轮」；**followUp**「本轮完整结束后再执行」；**选完选项必须再点「确认发送」**（否则弹层不关、消息未发）。\n'
          '  设置里「流式中发送（记忆）= 每次询问/记住」控制是否每次都问。\n'
          '- **MCP 添加/验证口径**（2026-10-10 批次 D 实测，零成本）：',
          'MEMORY 反馈语义')

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
