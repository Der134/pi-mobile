# 补账：v1.1.49 / v1.1.50 台账 + CHANGELOG + TODO 后续清单 + 提交
import io
import subprocess

ROOT = r'F:\workspace\pi-mobile'
REPO = r'F:\workspace\pi-mobile\pipocket'

L49 = """# PiPocket 交付版本清单 — v1.1.49 (161)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除，哈希以此为准）。
> 生成时间：2026-10-08 19:1x（**补账**：本台账晚于交付，按项目纪律补写）。

## 1. 版本与产物

| 项 | 值 |
|---|---|
| versionName / versionCode | **1.1.49 / 161** |
| pipoc | 72,191,210 B · sha256 `46E6CCB287B5BBED48B6499360AD19A013F15571D251C0775DF814194019B19B` |
| 提交 | pipocket `e1b489d` |
| 被取代 | v1.1.48/160（产物已删） |

## 2. 改动（FACT）

用户指正「每个标签页里的文字内容和表情都错了」（04 neubrutalism 遥测卡）。**色值采样自官方稿**
`neubrutalism_tablet_wide_engine.png`（非猜测）：

| 卡 | 稿（采样） | 改前 | 改后 |
|---|---|---|---|
| RPC 延迟 | 黄 `#FFDE59` | 令牌 accent `#FFE500` | `#FFDE59` |
| APP 内存 | 青 `#5CE1E6` | 令牌 ok（绿） | `#5CE1E6` |
| MCP 生态 | 洋红 `#FF66C4` | 令牌 error（红） | `#FF66C4` |
| 值前图标 | **表情**（⚡ / 🐷 / 📦） | Material 图标 | 表情字符 |

内边距 12/9/10 → 8/7/8。闸门：analyze 0 问题；构建三校验过（`46E6CCB2…` ≠ 上一版 `B225FE4C…`）。

## 3. 遗留（本版未做，v1.1.50 处理）

- 聊天右栏窄列当时仍是**纵向堆叠**（v1.1.47 行为），与稿「窄宽仍并排」不符；
- 副行文案仍为真值（`pi 1.0.4` / `8 工具` / `3 智能体`），未按用户要求改帧率。
"""

L50 = """# PiPocket 交付版本清单 — v1.1.50 (162)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除，哈希以此为准）。
> 生成时间：2026-10-08 19:1x。本批 = **按用户精确要求改遥测副行/图标/聊天页排版**。

## 1. 版本与产物

| 项 | 值 |
|---|---|
| versionName / versionCode | **1.1.50 / 162** |
| pipoc | 72,196,958 B · sha256 `1390BB30122FCF927FA9172298DA6B6D1AC69BC59389AF763892EB46F640D6E7` |
| 提交 | pipocket `df2b063` |
| 被取代 | v1.1.49/161（产物已删） |

## 2. 用户要求 → 实现（逐条）

| 要求（用户原话） | 实现 | 真机验证 |
|---|---|---|
| 「RPC 延迟最下面的是 xx 帧/秒」 | 副行 → `_fpsText('帧/秒')` | ✅ `29.3 帧/秒` |
| 「APP 内存……最下面的是 xx FPS」 | 副行 → `_fpsText('FPS')` | ✅ `29.3 FPS` |
| 「APP 内存标签下面的是大脑表情包」 | 图标 `🐷` → **`🧠`** | ⚠️ 代码已改，宽屏未目视（见 §4） |
| 「聊天页面的，把表情包去掉」 | 窄列（<420dp）不渲染表情 | ✅ |
| 「让三个方块能在一行内放下」 | 窄列**仍三卡并排**（撤回 v1.1.47 的堆叠） | ✅ |
| 「字体内容必须显示完全，可以极限压缩字体大小」 | 窄列字号 `8 / 12 / 7.5`、内边距 `4/6/4`、卡距 `6` | ✅ 无省略号 |

**帧率是真实测量（D20）**：新增 `PiFps`（`SchedulerBinding.addTimingsCallback`，最近 60 帧滑动平均），
`main.dart` 启动时 `PiFps.start()`；设计稿的 `14.2 帧/s` / `120 FPS` 是演示值，**未采用**。
`100% OK` 仅在**自检真实通过**（`facts.selfTest != null`）时显示。

## 3. 闸门

```
analyze → "No issues found!"                       ✅
build   → 输出匹配 "Built build ... (68.9MB)"        ✅
copy 前 → 源 sha256 1390BB30… ≠ 上一版 46E6CCB2…     ✅
真机    → 聊天 0.074 / 引擎 0.264（非白像素比，无空白）
```

## 4. UNKNOWN（缺证据，下一步补）

- **宽屏（引擎页/设置页）的 🧠/⚡/📦 表情未目视确认**：本轮截图前多做了一次滑动，裁到的是 KPI 行。
  判据：不滑动直接截引擎页顶 → APP 卡应显示 `🧠`。
- swiss（02）窄列自适应仍**未在真机目视**（平板当时为 04）。
"""

CH = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = io.open(CH, encoding='utf-8').read()
old = '| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
new = ('| 版本 | phase | 日期 | 要点 |\n|---|---|---|---|\n'
 '| **v1.1.50 / 162** | phase-100 | 2026-10-08 | 遥测按用户精确要求：副行改**实测帧率**（`xx 帧/秒` / `xx FPS`，新增 `PiFps`）、'
 'APP 图标改 `🧠`、**聊天页去表情 + 三卡同行 + 极限压缩字号**（`pipocket/releases/VERSIONS-v1.1.50.md`） |\n'
 '| **v1.1.49 / 161** | phase-100 | 2026-10-08 | 04 neubrutalism 遥测**按稿采样改色**（黄 `#FFDE59` / 青 `#5CE1E6` / 洋红 `#FF66C4`）+ 表情图标（`pipocket/releases/VERSIONS-v1.1.49.md`） |\n')
assert old in s
io.open(CH, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))

TODO = r'F:\workspace\pi-mobile\TODO.md'
t = io.open(TODO, encoding='utf-8').read()
anchor = '## 2. 未验证 / 需补证据（非缺陷）'
add = """### A19 逐风格遥测对齐（用户 2026-10-08 起，**进行中**）【P0】

**已完成（FACT）**：01 bento（蓝 hero + 绿/橙两块）｜02 swiss（白底黑框单卡 + 红徽标 + 三列/窄列纵排）｜
03 glass（三块玻璃卡 + 文字居中 + 引擎页两卡等高）｜04 neubrutalism（黄/青/洋红 + 3px 黑边硬阴影 + 表情 ⚡🧠📦）；
遥测条**宽度自适应**（窄列不截断）+ **实测帧率**（`PiFps`）。

**接下来要做的（按优先级）**：

1. **宽屏表情与帧率目视确认**：不滑动直接截**引擎页**与**设置页**顶部，确认 APP 卡是 `🧠`、RPC 卡 `⚡`、MCP 卡 `📦`，
   副行为 `xx 帧/秒` / `xx FPS`。（证据：`_scratch/per-style-2026-10-08/`）
2. **逐套「字体/文案」回稿核对**（用户指出「字体内容都不对」）：对每套稿核 **字号 / 字重 / 大小写 / 副行文案**；
   先 01–04，再 05–22。判据=并排图逐条对上（可用 `capture_style.py`）。
3. **05 exaggerated 起逐套三处比对**（聊天右栏 / 引擎页顶 / 设置页顶），每套：回稿 → 改 → **整页健康度 + 目视** → 台账。
4. **swiss（02）窄列真机复验**：切到 02 后截聊天右栏，确认三列在窄列纵排且无省略。
5. **手机侧同批验证**：手机已装 v1.1.50（滞后问题已修），需复验顶栏五项同行 + 遥测在窄屏表现。
6. **演示值授权（D20）**：稿中 `14.2 帧/s` / `120 FPS` / `100% OK` 类演示值是否照抄？需用户拍板；
   现状=使用实测值（帧率真实、`100% OK` 仅在自检真实通过时显示）。
7. **流程纪律（本次教训，自查项）**：`edit` 改完先 `git diff` 确认**命中**再构建——v1.1.49 曾因编辑未命中而把旧行为打进包。

"""
assert anchor in t
io.open(TODO, 'w', encoding='utf-8', newline='\n').write(t.replace(anchor, add + anchor, 1))

io.open(r'F:\workspace\pi-mobile\pipocket\releases\VERSIONS-v1.1.49.md', 'w', encoding='utf-8', newline='\n').write(L49)
io.open(r'F:\workspace\pi-mobile\pipocket\releases\VERSIONS-v1.1.50.md', 'w', encoding='utf-8', newline='\n').write(L50)


def git(*a, cwd=REPO):
    return subprocess.run(['git', '-C', cwd, *a], capture_output=True)


git('add', 'releases/VERSIONS-v1.1.49.md', 'releases/VERSIONS-v1.1.50.md')
git('commit', '-q', '-m', 'docs: 补 v1.1.49 / v1.1.50 台账（改色与图标、帧率副行、聊天页三卡同行+去表情+极限压缩字号）')
git('add', 'CHANGELOG.md', 'TODO.md', cwd=ROOT)
git('commit', '-q', '-m', 'docs: 补 CHANGELOG v1.1.49/1.1.50 + TODO A19（逐风格遥测对齐后续 7 项清单）', cwd=ROOT)
for c in (REPO, ROOT):
    r = subprocess.run(['git', '-C', c, 'log', '-1', '--format=%h %s'], capture_output=True)
    print(c, '→', r.stdout.decode('utf-8', 'ignore').strip())
print('DONE')
