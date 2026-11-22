import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-34s append' % path)
    N[0] += 1


def sub(path, old, new, tag):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-34s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('HIT   %-34s %s' % (path, tag))
    N[0] += 1
    return True


app('_scratch/paid-batch-a-2026-10-10/README.md', '''

---

## 21. 第十四批：A7 全补（语义）（v1.2.29 / 218）

**审计口径修正（FACT）**：把 `hint` 计入「可朗读」后重新定性 7 个无标签节点：
- 两处 `EditText`（composer `输入消息，或继续输入命令名…` / 会话搜索框 `搜索会话（标题 / 目录）`）**带 hint** ⇒ TalkBack 会朗读 ⇒ **不重复加标签**；
- **真正无标签**的是 1 个 `View`（聊天「＋」附件键 `[955,1899][1045,1989]`，连 hint 都没有 —— 全 App 唯一完全无标签的可点控件）+ 4 个 `Switch`（会话过滤 + 设置页 3 个）。

**落地（3 文件 5 处，无视觉改动）**：`PiSwitch` 新增可选 `semanticLabel`（设置页 `_switch(title,…)` 与工具开关两处传名）；
会话过滤开关补 `Semantics(label: '只看当前工作区')`；聊天圆钮 helper 新增 `semanticLabel`（＋/发送/停止生成）。

**真机复扫（FACT，v1.2.29）**：

| 页面 | 可点 | 无标签 |
|---|---|---|
| 引擎 | 9 | 0 |
| 会话 | 10 | 0 |
| 聊天 | 26 | 0 |
| 设置 | 34 | 0 |
| **合计** | **79** | **0（0.0%）**（此前 73 / 7 = 9.6%） |

**未验证**：本机无 TalkBack ⇒ 未做端到端朗读；焦点顺序未设计。

## 22. 第十五批：手机侧覆盖安装 + 冒烟（零成本）+ A8 勘察 + P3/P4 决策落定

### 22.1 手机侧（`3B1647011PA00000`，本轮已接入）

| 项 | 结果（FACT） |
|---|---|
| 之前版本 | **v1.2.13 / 202**（与 TODO 记载一致） |
| 覆盖安装 | `adb install -r pipocket-v1.2.29-…apk` ⇒ **v1.2.29 / 218**，数据保留（`install -r`） |
| 启动 | 前台 = `com.pipocket.pipoc/MainActivity`；截图 **1440×3168** 非白 0.16 ✓ |
| 引擎 | 引擎页关键行 = **`引擎运行中 · 前台 Service · 已自愈 0 次 · 上次自检 1.8s ✓`** ⇒ 手机引擎正常 |
| A9 | 会话页出现 **`全部工作区` / `只看当前工作区`** ✓（v1.2.20 功能在手机端可见） |
| A7 | 4 页（引擎/会话/聊天/设置）**可点 45 / 无标签 0** ✓（手机端同样干净） |
| 收尾 | 返回 launcher（未改手机任何设置）✓ |
| 锁屏 | 冒烟前 `isKeyguardShowing=false` 确认未锁屏（**未做任何解锁/绕过动作**） |

### 22.2 A8 勘察（FACT + 设计定稿，实现待下一轮）

- **现状**：`workspace_manager.dart` 已有**免权限**路径 —— `appExternalDir()` = `/sdcard/Android/data/<pkg>/files`，且 `defaultPath()` 就是它；
  `hasAllFilesAccess()` / `openAllFilesAccessSettings()` 管「任意目录」路径。`dir_picker.dart` 用 `Directory(path).list()`（POSIX）⇒ **任意目录必然要 all-files**（代码依据 `dir_picker.dart:3-11`）。
  ⇒ 「SAF 单目录授权」在**工作区**场景不可行（引擎是子进程、需真实路径），这一点 v1.2.24 已判定；
  **本轮给出「其他实现办法」**：
- **方案 B（定稿，待实现）**：**SAF 选目录 → 一次性拷贝进 App 专属工作区**。
  Kotlin 侧：`ACTION_OPEN_DOCUMENT_TREE` + `takePersistableUriPermission` + `DocumentFile.fromTreeUri().listFiles()` 递归拷贝到
  `<appExternal>/imported/<folderName>/`（带上限与进度）；Dart 侧：新增 method channel 调用，返回新工作区路径并 `enter()`；
  UI：`dir_picker` 在**无 all-files** 时提供「从系统选择目录导入（免『所有文件访问』）」入口，并**明确标注「一次性拷贝、不与源目录同步」**。
  **代价（必须写进 UI/文档）**：占双份磁盘、不同步、大目录耗时长。
- **方案 A（已存在，本轮只做口径确认）**：默认工作区就是 App 专属目录（无需任何权限）⇒ 用户不授权也能用，只是「不是任意目录」。
- **方案 C（不做）**：把工作区 I/O 全面改走 SAF（内容 URI），需把文件拷进私有目录再让引擎读 ⇒ 语义破坏（与在该目录新开 pi 不等价），不在本轮范围。

### 22.3 P3 / P4 决策落定（用户 2026-10-10 拍板）

- **P3（B19 官方两套的「非默认亮度变体」无稿）**：**沿用现状**（亮度无关语义；22 亮 / 21 暗 都不白屏，v1.2.28 前实测非白 0.280 / 0.999）。
- **P4（C6 npm 资产瘦身）**：**不瘦身**（保留完整 `docs/`+`man/`，弃 ~0.57 MB 体积收益）。
''')

app('CHANGELOG.md', '''### 2026-10-10（六十七期）— **手机侧覆盖安装 + 冒烟（v1.2.13 → v1.2.29）+ A8「其他实现办法」勘察定稿 + P3/P4 决策落定**（零成本；手机侧**无代码改动**）

1. **手机侧（FACT）**：`3B1647011PA00000` 本轮接入且**未锁屏**（`isKeyguardShowing=false`，未做任何解锁动作）⇒
   `install -r` 覆盖安装：**v1.2.13 / 202 → v1.2.29 / 218**（数据保留）；启动正常（1440×3168，非白 0.16）；
   引擎页读到 **`引擎运行中 · 上次自检 1.8s ✓`**；会话页出现 **`全部工作区` / `只看当前工作区`**（A9 在手机端可见）；
   4 页可点 45 / **无标签 0**（A7 在手机端同样干净）；收尾返回 launcher，未改手机任何设置。
2. **A8 勘察（FACT）**：`workspace_manager.dart` 已有免权限路径（`appExternalDir()` = `/sdcard/Android/data/<pkg>/files`，且 `defaultPath()` 即它）；
   `dir_picker.dart:3-11` 明示任意目录必须 all-files（POSIX 列举）。**「其他实现办法」定稿 = 方案 B**：
   **SAF 选目录（`ACTION_OPEN_DOCUMENT_TREE` + 持久授权）→ 递归拷贝进 App 专属工作区 → 作为工作区**，
   UI 明确「一次性拷贝、不同步」，并列明代价（双份磁盘/不同步/大目录耗时）。**实现待下一轮**（需 Kotlin + 真机验证）。
3. **P3 决策**：官方两套的「非默认亮度变体」（22 亮 / 21 暗）**沿用现状语义**（判据①不白屏已过：非白 0.280 / 0.999）。
4. **P4 决策**：内置 npm 资产**不瘦身**（保留 `docs/`+`man/`，放弃约 0.57 MB 体积收益）。
5. 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §22（`pw5.txt` + `phone_*` 截图）。

### 2026-10-10（六十六期）— **A7 全补：可点节点语义从 7/73 降到 0/79**（**v1.2.29 / 218**）

1. **审计口径修正（FACT）**：`hint` 计入「可朗读」⇒ 两处 `EditText`（composer / 会话搜索框）**带 hint**，TalkBack 会朗读，**不重复加标签**；
   真正无标签的是 **1 个 `View`（聊天「＋」附件键，连 hint 都没有）+ 4 个 `Switch`**。
2. **落地（3 文件 5 处，无视觉改动）**：`PiSwitch` 新增可选 `semanticLabel`（设置页 `_switch(title,…)` 与工具开关两处传名）；
   会话「只看当前工作区」开关补标签；聊天圆钮 helper 新增 `semanticLabel`（＋ / 发送 / 停止生成）。
3. **真机复扫（FACT）**：4 页 **79 可点 / 无标签 0（0.0%）**（此前 73 / 7 = 9.6%）。
4. **未验证**：本机无 TalkBack ⇒ 未做端到端朗读复核；语义焦点顺序未单独设计（均已登记）。
5. 闸门：analyze 0 / 逻辑测试 **42/42**（+`a11y_semantics_test` 15 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.29。
6. 交付记录 [VERSIONS-v1.2.29.md](pipocket/releases/VERSIONS-v1.2.29.md)；证据 §21。

''')

sub('TODO.md', '- **P3 · B19：官方两套主题的「非默认亮度变体」无设计稿**',
    '- **P3 · B19**：✅ **用户拍板「沿用现状」（2026-10-10）** —— 22 亮 / 21 暗 沿用亮度无关语义，判据①不白屏已实测通过（非白 0.280 / 0.999）。\n'
    '- （原条目保留）**P3 · B19：官方两套主题的「非默认亮度变体」无设计稿**', 'TODO P3 决策')
sub('TODO.md', '- **P4 · C6：内置 npm 资产是否瘦身**',
    '- **P4 · C6**：✅ **用户拍板「不瘦身」（2026-10-10）** —— 保留完整 `docs/`+`man/`（放弃约 0.57 MB 体积收益）。\n'
    '- （原条目保留）**P4 · C6：内置 npm 资产是否瘦身**', 'TODO P4 决策')

app('TODO.md', '''

#### A7 · 语义全补——✅ 已完成（2026-10-10，v1.2.29 / 218）
- 口径：`hint` 计入「可朗读」⇒ 带 hint 的输入框**不加**标签；真机复扫 4 页 **79 可点 / 无标签 0**（此前 73 / 7）。
- 未验证：本机无 TalkBack（端到端朗读未做）；焦点顺序未设计。证据 §21。

#### A8 · 「SAF 单目录授权」替代实现——📐 **设计定稿，待实现**（2026-10-10）
- 现状：任意目录必须 all-files（`dir_picker.dart:3-11`）；免权限路径 = App 专属目录（`appExternalDir()`，已是首次运行默认）。
- **方案 B（选它）**：`ACTION_OPEN_DOCUMENT_TREE`（+`takePersistableUriPermission`）→ `DocumentFile` 递归拷贝到
  `<appExternal>/imported/<name>/` → 返回该路径并 `enter()`；UI 在无 all-files 时给入口，标注「**一次性拷贝、不同步**」。
- 代价：双份磁盘、不同步、大目录耗时；**判据**：真机在**未授 all-files** 下选一个目录 → 导入成功 → 引擎在该目录能读写（`/tree` 或 `bash` 实验）。
''')
print('\n共 %d 处' % N[0])
