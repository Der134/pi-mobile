import pathlib
ROOT = pathlib.Path(r'F:\workspace\pi-mobile')
PK = ROOT / 'pipocket'
miss = []

def rep(fname, old, new):
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:55].replace('\n', '\\n')))
        return
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

def append(path, text):
    with pathlib.Path(path).open('a', encoding='utf-8') as f:
        f.write(text)

# ── ISSUE-088 ──
(PK / 'issues' / 'ISSUE-088.md').write_text("""# ISSUE-088 带附图的消息在聊天页出现**两条气泡**（回显去重失配）

> **状态**：✅ **已修复 + 真机 A/B（2026-10-10，v1.2.9 / 198）**。
> **发现方式**：付费轮 B12（图片附件真机）第一轮截图里直接可见 —— 同一条带图消息出现两条相同气泡。

## 1. 现象与根因（FACT）

- **现象**：发送带附件的消息后，聊天页出现**两条**内容相同的用户气泡；第二条还多一行
  `[Image: original 2136x3200, displayed at 1335x2000. Multiply coordinates by 1.60 to map to original image.]`。
- **根因**：`chat_reducer.dart` 的用户回显去重是**精确文本比对**
  （`pendingUserEcho.indexWhere((r) => r['text'] == txt)`，ISSUE-012 引入）。
  带附件时：
  - 本地入账文本 = App 自己拼的 `（附件：图片 x.png，已作为视觉输入）\\n\\n<prompt>`（`chat_page.dart:961`）；
  - 引擎回显文本 = 同一段 **+ pi 追加的图片归一化注记 `[Image: …]`**（`inputLimits.images.resize` 生效后的说明）。
  ⇒ 两者**不再逐字相等** ⇒ 匹配失败 ⇒ 引擎那条被 `absorbMessage` 当**新用户消息**吸收 ⇒ 重复气泡。

## 2. 修复（FACT）

`app/lib/chat_reducer.dart` 新增 `_matchPendingEcho(String txt)`：
① 先精确匹配（原行为不变）；② 不中时**仅当**「引擎文本以本地文本开头，且多出部分以 `[Image: …]` 开头」才认作同一条。
`handleEvent` 的 user 分支改用该函数。

**为什么不做「宽松前缀匹配」**：那会把「先发 `hi`、紧接着真的又发 `hi there`」误判成回显而**吞掉一条用户消息**（更坏）。
故只在追加段**确为** pi 的图片注记时匹配 —— 并为此写了 2 条负例断言锁住。

## 3. 测试（FACT）

`app/test/logic/chat_reducer_test.dart` 新增 **7 条**断言：
精确匹配不回归、附图回显被认作同一条（无重复）、匹配后待抑制项被消费、`absorb` 模式带注记仍吸收、
**负例①** 前缀相同但非图片注记 ⇒ 当新消息吸收、**负例②** 未消费待抑制项、换行后非 `[Image: …]` ⇒ 也当新消息。
闸门：`dart analyze` 0；逻辑测试 **31/31 文件**全绿。

## 4. 真机 A/B（FACT）

| 版本 | 同一操作（附图 + 发送） | 气泡数 | 截图 |
|---|---|---|---|
| v1.2.8 / 197 | 附 `a12c.png` | **2 条（重复）** | `_scratch/paid-round-2026-10-10/a_vision_reply.png` |
| v1.2.9 / 198 | 附 `a12d.png` | **1 条** | `…/b_after_v129_single_bubble.png`、`…/c_after_v129_reply.png` |

## 5. 未验证 / 残余（如实）

- **UNKNOWN**：v1.2.9 那轮助手回复正文的**字号/颜色明显小于正文**（疑似被渲染成思考块，或主题正文样式），**未判定**；
  判定需要该消息的块类型（App 私有会话文件 adb 不可读）或另做一次对照。
- **UNKNOWN**：其它「引擎会追加文本」的路径（如超大工具结果截断注记）是否也会造成同类失配 —— 未逐一排查。
""", encoding='utf-8')

# INDEX 行
rep('pipocket/issues/INDEX.md', '**明确不做**', """| ISSUE-088 | 带附图的消息在聊天页出现**两条气泡**（回显去重失配）（新建，2026-10-10，付费轮 B12 真机发现） | ✅ **已修复 + 真机 A/B（2026-10-10，v1.2.9/198）**。**根因**：回显去重是**精确文本比对**（`chat_reducer.dart` `pendingUserEcho.indexWhere((r) => r['text'] == txt)`），而带附件时 pi 会在用户消息文本后追加图片归一化注记 `[Image: original 2136x3200, displayed at 1335x2000 …]` ⇒ 本地文本与引擎回显不再逐字相等 ⇒ 失配 ⇒ 引擎那条被当新消息吸收 ⇒ **同一条消息两条气泡**。**修复**：新增 `_matchPendingEcho()`（先精确；不中时**仅当**追加段以 `[Image: …]` 开头才认作同一条，避免误吞「hi」后真发的「hi there」）+7 条断言（含 2 条负例）；逻辑测试 31/31。**A/B**：v1.2.8 双气泡 ⇒ v1.2.9 单气泡。**未验证**：回复正文字号偏小是否为块类型误判（未判定）；其它引擎追加注记路径未排查。证据 `_scratch/paid-round-2026-10-10/` |

**明确不做**""")

print('miss =', len(miss))
for m in miss:
    print('MISS', m[0], '|', m[1])
