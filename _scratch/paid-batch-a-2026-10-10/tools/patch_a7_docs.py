import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-34s append' % path)
    N[0] += 1


app('pipocket/docs/progress.md', '''

---

## phase-142（2026-10-10）— A7 全补：可点节点语义补齐（**v1.2.29 / 218**）

- **用户指令**：拍板「A7 全补」（P5 选项 A 的加强版 ⇒ 不限于那 7 个，把同类控件一并补）。
- **审计口径修正（FACT）**：`hint` 计入「可朗读」—— 两处 `EditText`（composer / 会话搜索框）**带 hint**，TalkBack 会朗读 ⇒ **不重复加标签**；
  真正无标签的是 **1 个 `View`（聊天「＋」附件键，连 hint 都没有）+ 4 个 `Switch`**。
- **落地**：`PiSwitch` 新增可选 `semanticLabel`（设置页 `_switch(title,…)` 与工具开关两处传名）；会话「只看当前工作区」开关补标签；
  聊天圆钮 helper 新增 `semanticLabel`（＋/发送/停止生成三个键）。共 3 文件 5 处，无视觉改动。
- **真机复扫（FACT）**：4 页 **79 可点 / 无标签 0（0.0%）**（此前 73 / 7 = 9.6%）。
- **未做（如实）**：本机无 TalkBack ⇒ **未做端到端朗读复核**；焦点顺序未单独设计。
- 闸门：analyze 0 / 逻辑测试 **42/42**（+`a11y_semantics_test` 15 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.29。
''')

app('pipocket/docs/acceptance.md', '''

## 48. A7 全补（可点节点语义）（phase-142，2026-10-10，v1.2.29 / 218）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 无标签可点节点归零 | 4 页复扫 = 0（口径：text/content-desc/**hint** 任一即算可朗读） | ✅ 0/79 |
| 2 | 「＋」附件键（原完全无标签） | 有 `Semantics(label:, button:)` | ✅ 契约断言 |
| 3 | 会话过滤开关 | 有标签「只看当前工作区」 | ✅ |
| 4 | 设置页开关 | `PiSwitch.semanticLabel` 传设置名（2 处调用点） | ✅ |
| 5 | 带 hint 的输入框不双读 | composer / 搜索框**不加** label | ✅ 契约断言 |
| 6 | 未传标签时行为不变 | `if (semanticLabel == null) return btn;` | ✅ |
| 7 | 无视觉回归 | 仅语义层改动（未动装饰） | ✅ |
| 8 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 42/42；`8AAA9701…22A7` |
| — | **未验证** | TalkBack 端到端朗读（本机无 TalkBack）；焦点顺序设计 | ⚠️ 已登记 |
''')
print('\n共 %d 处' % N[0])
