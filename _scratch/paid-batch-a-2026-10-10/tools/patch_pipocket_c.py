import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-28s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-28s %s' % (path, tag))
    N[0] += 1
    return True


# ── pipocket progress phase-135 ─────────────────────────────────────
p = ROOT + r'\pipocket\docs\progress.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## phase-135（2026-10-10）— B4 修复（中止不落兜底，v1.2.17 / 206）+ 批次 C 端到端（codemode / tool_search）

- **B4（用户拍板「现在就修」）**：`chat_reducer.friendlyError()` 加 **abort/取消类分支**
  （`aborted`/`cancelled`/`canceled`/`terminated`/`已中止`/`已取消`）⇒ 正文改
  「已按你的要求中止，本次回复不完整 → 可直接重发，或继续提问从当前上下文接着走。」；`friendly_error_test` **+16 断言** ⇒ 逻辑测试 **35/35**。
  **真机（FACT）**：中止后错误卡 = `⚠ 已中止` + 上述可执行正文 + `原始错误：Request was aborted`，**不再出现兜底 `请求失败。`**（`shots/pb6_02_aborted.png`）。
- **批次 C（FACT，<$0.01）**：设置 → 内置工具按**行主序**开 `codemode`(+ 第 5 行左) 与 `tool_search`（第 5 行右）
  ⇒ 快照 `[T,T,T,T,T,F,F,F,F,F]` → `[T,T,T,T,T,F,F,F,T,T]` → 重启引擎：
  ① **codemode**：工具卡入参 `{"code":"return await tools.bash({ command: \\"echo CODEOK\\", timeout: null });"}` → 输出 **`CODEOK`**
  ⇒ **模型发起 → 脚本内真调 bash**（F1/U9 一直缺的端到端证据）；② **tool_search**：真实回执「No matching tools found. The bash tool is already loaded…」。
  还原：两开关回 F + 引擎重启。
- **闸门**：`dart analyze` 0 / 逻辑测试 **35/35** / 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 **1.2.17**。
- **残余**：`httpIdleTimeoutMs` 超时样本（两次定位失败，第二次误触桌面图标已恢复）；steer/followUp 抽样；中止正文「已中断」标记未定。
- 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §9；交付记录 `releases/VERSIONS-v1.2.17.md`。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('HIT   pipocket/docs/progress.md    phase-135')
N[0] += 1

# ── pipocket acceptance §41 ────────────────────────────────────────
p2 = ROOT + r'\pipocket\docs\acceptance.md'
s2 = io.open(p2, encoding='utf-8').read()
add2 = '''

## 41. B4 修复 + 批次 C 端到端（phase-135，2026-10-10，v1.2.17 / 206）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 中止类正文不落兜底 | 错误卡正文可执行、无 `请求失败。` | ✅ 「已按你的要求中止…」+ 明细 `Request was aborted` |
| 2 | 中止关键词族 | aborted/cancelled/canceled/terminated/已中止/已取消 | ✅ 16 条断言（含顺序回归） |
| 3 | codemode 端到端 | 模型发起 codemode → **脚本内调 bash** → 输出哨兵 | ✅ 入参 `tools.bash({command:"echo CODEOK"})` → `CODEOK` |
| 4 | tool_search 端到端 | 工具卡执行 + 真实回执 | ✅「No matching tools found…」 |
| 5 | 开关可开可还原 | 开关快照前后一致 + 引擎重启 | ✅ `[T,T,T,T,T,F,F,F,T,T]` → 还原 `[T,T,T,T,T,F,F,F,F,F]` |
| 6 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 35/35；`919C07A0…2C7B` |
| — | **未验证（不计 PASS）** | `httpIdleTimeoutMs` 超时样本；steer/followUp 抽样；中止正文「已中断」标记 | ⚠️ |
'''
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2.rstrip() + '\n' + add2)
print('HIT   pipocket/docs/acceptance.md  §41')
N[0] += 1
print('\n共 %d 处命中' % N[0])
