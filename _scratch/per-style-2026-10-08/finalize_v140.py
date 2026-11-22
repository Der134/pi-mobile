# v1.1.40 收尾：台账 + AGENTS 硬规则（L24 复发升级）+ 提交
import io
import subprocess

REL = r'F:\workspace\pi-mobile\pipocket\releases\VERSIONS-v1.1.40.md'
AG = r'F:\workspace\pi-mobile\AGENTS.md'
LES = r'F:\workspace\pi-mobile\LESSONS.md'

ledger = """# PiPocket 交付版本清单 — v1.1.40 (152)

> 唯一入库的交付记录（`releases/*.apk` 被 `.gitignore` 排除，哈希以此为准）。
> 生成时间：2026-10-08 18:2x。本批 = **修复我在 v1.1.39 引入的整页空白事故**（真实事故，非预防性改动）。

## 1. 版本与产物

| 项 | 值 |
|---|---|
| versionName / versionCode | **1.1.40 / 152** |
| pipoc | 72,187,258 B · sha256 `3783860AAE30B65DF24D0372D57B93F9F6519E9883DE3420032E52FAD1484617` |
| pipog | 未构建（登记待办） |
| 安装 | 平板已装 v1.1.40（当前风格 01 bento） |
| 被取代 | v1.1.39/151（**事故版本，产物已删**） |

## 2. 事故（FACT）

**现象**：v1.1.39 装机后，**引擎页整页空白**（只剩左侧 rail），设置页同样异常；用户实测指正「你把页面做坏了」。

**判据（可复现）**：整屏「非白像素比」采样 —— 事故版引擎页 **0.006**，修复后 **0.245**（聊天 0.076 / 设置 0.167）。
截图：`_scratch/per-style-2026-10-08/broken_engine_s.png`（空白）vs `fix_engine_s.png`（正常）。

**根因**：v1.1.39 的 `_telemetry()`（`ui/theme_signature.dart`）里写了
`Row(crossAxisAlignment: CrossAxisAlignment.stretch, children: [...])`，
而该组件渲染在**高度无界的 ListView** 内 ⇒ 布局异常 ⇒ release 下整页空白。
**这与 LESSONS L24（v1.1.14 空白页事故）是同一根因的复发。**

**修复**：去掉该 Row 的 `stretch`（默认 center；两块高度由内容决定），并就地加注释禁止再犯。

## 3. 升级为规则（AGENTS §5.5 生命周期：会重复发生 → 进 AGENTS.md）

已在 `AGENTS.md` §5.2 增加硬规则：
> **禁止在高度无界的父级（ListView / 可滚动 Column / 未定高 Stack 子项）内使用 `CrossAxisAlignment.stretch`**；
> 需要等高分栏用 `IntrinsicHeight` 或给固定高度；**改完必须真机截图验页（非白像素比 + 目视）**——
> 该坑已在 v1.1.14（L24）与 v1.1.39 两次导致整页空白。

## 4. 同时交付：目标形态在真机成立（FACT，`fix_engine_s.png`）

引擎页顶部 = **蓝底 `RPC 管道遥测`**（`788ms 延迟` + 白胶囊徽标 + 副行 `pi 1.0.4 · node 26.4.0`）
→ **绿底 `APP 内存 360MB`** + **橙底 `MCP 生态 0 次`**（两块等分）；其下 `引擎运行中`（一行三键）与 KPI 一行四卡均正常。

## 5. 闸门

- `dart analyze`（workdir = `pipocket/app`）→ **No issues found!**
- 真机三页截图 + 非白像素比采样（本页 §2）。
"""
io.open(REL, 'w', encoding='utf-8', newline='\n').write(ledger)

# AGENTS 硬规则
s = io.open(AG, encoding='utf-8').read()
anchor = '- **`dart analyze` 零问题**是提交门槛。'
add = anchor + """

- **禁止在高度无界的父级内用 `CrossAxisAlignment.stretch`**（ListView / 可滚动 Column / 未定高 Stack 子项）：
  会触发布局异常并让 **release 下整页空白**。需要等高分栏用 `IntrinsicHeight` 或给定高度。
  该坑已两次致整页空白：v1.1.14（[LESSONS.md](LESSONS.md) L24）与 **v1.1.39**（引擎/设置页空白，用户实测发现）。
  **改完必须真机截图验页**（非白像素比 + 目视），不得只凭 `dart analyze` 通过就交付。"""
assert anchor in s, 'AGENTS anchor missing'
io.open(AG, 'w', encoding='utf-8', newline='\n').write(s.replace(anchor, add, 1))

# LESSONS 追加
t = io.open(LES, encoding='utf-8').read()
t = t.rstrip() + """

## L25（2026-10-08）同一根因复发：stretch 在无界高度内 ⇒ 整页空白，且我交付前没验页

- **现象**：v1.1.39 装机后引擎页/设置页整页空白（只剩 rail）；用户实测发现，我此前只跑了 `dart analyze` 就交付。
- **根因**：新写的遥测块里 `Row(crossAxisAlignment: stretch)` 位于高度无界的 `ListView` 内 —— 与 L24（v1.1.14）**完全相同**。
- **为什么没被拦住**：① 我把「analyze 通过」当成「可以交付」；② 我在同一次运行里只看并排图的**右栏局部**，
  没看**整页**；③ 空白的判据（非白像素比）此前没有固化。
- **已升级为硬规则**（AGENTS.md §5.2）+ 固化判据：**非白像素比**采样（事故 0.006 vs 正常 0.167–0.245）+ 整页截图目视。
- **纪律**：**布局类改动，交付前必须整页截图**；局部并排图不能替代整页验证。
"""
io.open(LES, 'w', encoding='utf-8', newline='\n').write(t)
print('ledger + AGENTS + LESSONS written')

repo = r'F:\workspace\pi-mobile\pipocket'
root = r'F:\workspace\pi-mobile'


def git(*a, cwd=repo):
    subprocess.run(['git', '-C', cwd, *a], capture_output=True)


git('add', 'app/lib', 'app/pubspec.yaml', 'releases/VERSIONS-v1.1.40.md')
git('commit', '-q', '-m', 'v1.1.40: 修复 v1.1.39 引入的整页空白事故（遥测块 Row stretch 在无界高度内）',
    '-m', '- 根因：_telemetry 内 Row(crossAxisAlignment: stretch) 位于 ListView（高度无界）⇒ release 整页空白，与 L24 同源',
    '-m', '- 修复：去掉 stretch + 就地注释禁止再犯；真机三页复验：非白像素比 0.076/0.245/0.167（事故版 0.006）',
    '-m', '- 同时保留目标形态：蓝底 RPC 管道遥测 hero + 绿/橙两块等分',
    '-m', '- analyze(app) 0；pipoc 覆盖 releases（152）；v1.1.39 事故版产物已删')
git('add', 'AGENTS.md', 'LESSONS.md', cwd=root)
git('commit', '-q', '-m', 'docs: 把「无界高度内禁 stretch」升级为 AGENTS 硬规则 + LESSONS L25（同因复发，交付前必须整页截图）', cwd=root)
for cwd in (repo, root):
    r = subprocess.run(['git', '-C', cwd, 'log', '-1', '--format=%h %s'], capture_output=True)
    print(cwd, '→', r.stdout.decode('utf-8', 'ignore').strip())
