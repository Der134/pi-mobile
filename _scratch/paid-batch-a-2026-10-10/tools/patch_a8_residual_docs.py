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


app('pipocket/releases/VERSIONS-v1.2.32.md', '''

# PiPocket 交付版本清单 — v1.2.32 (221)

> 生成：2026-10-10。本批 = **A8 残余**：导入**进度反馈**（原生 → Dart 回推 + 进度弹窗）+ 「最近」路径行为核实。
> 证据包：`_scratch/paid-batch-a-2026-10-10/README.md` §28（+ `qd*`/`qe*`/`qf1` 脚本与截图）。

## 1. 版本与产物

| 项 | 值 |
|---|---|
| versionName / versionCode | **1.2.32 / 221** |
| 产物 | `pipocket-v1.2.32-arm64-release.apk` · **72,331,006 B** |
| sha256 | `55B43DFAB6558E65C464714791AFF053C9F59948602F0F63530D1F3D639D006E` |
| 装机 | 平板 `02888C1205441540` ✅ |

## 2. 改了什么

| 侧 | 内容 |
|---|---|
| Kotlin | 同一 `pipocket/picker` 通道**双向使用**：`copyTree` 每 **25** 个文件（`IMPORT_PROGRESS_EVERY`）在 UI 线程 `invokeMethod("importProgress", {copied})` 回推 |
| Dart `workspace_manager` | `onImportProgress` 回调 + `_ensureProgressHook()`（幂等装处理器，读 `args['copied']`） |
| Dart `dir_picker` | 导入期间显示**不可点掉**的「正在导入…」弹窗：`已拷贝 N 个文件`（300ms 轮询刷新）+ 上限提示；结束 `ticker.cancel()` 并解除回调 |

契约测试 `a8_import_progress_test`（**17 条**）⇒ 逻辑测试 **45/45**。

## 3. 验证（如实）

| 项 | 结果 |
|---|---|
| 契约 + 闸门 | ✅ analyze 0 / 45/45 / 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.32 |
| App 回归 | ✅ 装机后前台正常、**v1.2.32**、引擎运行中、**5 条用户会话**、`accel=1` |
| **「最近」含导入目录** | ✅ **实测已满足**（浏览器页 dump：`最近 = default / saf-import-test / Download`）⇒ 先前「导入目录不进最近」的登记**有误**（`setCurrentPath` 本就写入 `_kRecent`） |
| **进度弹窗真机取证** | ⚠️ **未取得**：SAF 选择器导航在**残留态**下三次未到达「允许」步（选择器停在旧视图，`Download`/夹具名匹配不到），App 未回前台 ⇒ 无进度窗口截图。**不声称 PASS** |

## 4. 残余与下一步

1. **进度弹窗的真机取证**：需先**彻底清掉选择器状态**（`am force-stop com.google.android.documentsui` + 从 App 重新进入），再做一次干净导入；
   建议**顺手改善**：给 `ACTION_OPEN_DOCUMENT_TREE` 加 `EXTRA_INITIAL_URI`（指向共享存储根/Download）—— 既让用户少点几步，也让自动化有确定起点。
2. 大目录上限 5000 仍是**截断**语义（无「已截断」提示）。
3. 进度回推按「文件数」计数，不含字节数（超大单文件时进度跳动不明显）。
''')

app('pipocket/docs/progress.md', '''

---

## phase-145（2026-10-10）— A8 残余：导入进度反馈（**v1.2.32 / 221**）

- **用户指令**：「继续」⇒ 执行 A8 体验残余（大目录进度 + 导入目录进「最近」）。
- **改码**：Kotlin 同通道**双向**回推进度（每 25 个文件，UI 线程 `invokeMethod("importProgress")`）；
  Dart `WorkspaceManager.onImportProgress` + 幂等处理器；`dir_picker` 显示不可点掉的「正在导入…／已拷贝 N 个文件」（300ms 刷新，结束取消 timer 并解除回调）。
- **验证**：契约 17 条 ⇒ 逻辑测试 **45/45**；装机后 App 正常运行（v1.2.32 / 引擎运行 / 5 条会话）。
- **「最近」**：**实测已满足**（dump 见 `最近 = default / saf-import-test / Download`）⇒ 先前登记有误（`setCurrentPath` 已写 `_kRecent`）。
- **未取证（如实）**：**进度弹窗真机截图未拿到** —— SAF 选择器在残留态下导航三次未到「允许」，App 未回前台。**下一步**：清选择器状态后重跑；并建议给 `ACTION_OPEN_DOCUMENT_TREE` 加 `EXTRA_INITIAL_URI`（同时改善 UX 与自动化确定性）。
''')

app('pipocket/docs/acceptance.md', '''

## 51. A8 残余：导入进度反馈（phase-145，2026-10-10，v1.2.32 / 221）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 原生回推进度 | 每 25 文件 `invokeMethod("importProgress")`，UI 线程 | ✅ 契约 4 条 |
| 2 | Dart 收发接线 | `onImportProgress` + 幂等处理器 + 读 `copied` | ✅ 契约 4 条 |
| 3 | UI 进度弹窗 | 不可点掉 + 「已拷贝 N 个文件」+ 上限提示 | ✅ 契约 4 条 |
| 4 | 清理与解绑 | 结束 `ticker.cancel()` + 回调置 null | ✅ 契约 2 条 |
| 5 | 「最近」含导入目录 | 浏览器页 dump 出现导入目录 chip | ✅ **实测满足**（先前登记有误） |
| 6 | 闸门 + App 回归 | analyze 0 / 45/45 / 装机 / 引擎与 5 条会话正常 | ✅ `55B43DFA…D006E` |
| — | **未取证** | 进度弹窗真机截图（SAF 残留态导致三次未到「允许」） | ⚠️ 已登记 + 下一步 |
''')

app('_scratch/paid-batch-a-2026-10-10/README.md', '''

---

## 28. 第二十一批：A8 残余（进度反馈）+「最近」核实（v1.2.32 / 221）

### 28.1 改码（三处）

Kotlin：`pickerChannelRef` 保存通道 → `copyTree` 每 **25** 个文件在 UI 线程 `invokeMethod("importProgress", {copied})`；
Dart：`WorkspaceManager.onImportProgress` + `_ensureProgressHook()`（幂等）→ `dir_picker` 显示**不可点掉**的
「正在导入…／已拷贝 N 个文件」弹窗（300ms 刷新；结束取消 timer 且回调置 null）。契约 `a8_import_progress_test` **17 条**。

### 28.2 「最近」核实（FACT，**更正先前登记**）

先前 §23.7 记「导入目标不在最近列表」——本次 dump 浏览器页可见 `最近：default / saf-import-test / Download` ⇒
**导入目录本来就会进「最近」**（`setCurrentPath()` 已写 `_kRecent`）⇒ **该残余不成立**，已更正。

### 28.3 未取证：进度弹窗真机截图（如实）

三次尝试（`qd1`/`qd2`/`qe1`）都在 **SAF 选择器**卡住：选择器保留上次视图状态，`Download`/夹具名匹配不到 ⇒ 未到「允许」步、
App 未回前台 ⇒ **拿不到进度窗口截图**。触发条件与现象已记录；**结论：不声称 PASS**。
**下一步**：① 先 `am force-stop com.google.android.documentsui` 再干净走一遍；② 建议给 `ACTION_OPEN_DOCUMENT_TREE` 加
`EXTRA_INITIAL_URI`（指向 Download/共享存储根）—— 同时改善 UX 与自动化确定性。

### 28.4 现场恢复（FACT）

`appops --uid allow` ✓；浏览器页「在当前目录新开会话」回默认工作区 ✓；删 `imported/` 与 `/sdcard/Download/saf-*` 夹具 ✓；
**v1.2.32** / 引擎运行中 / **5 条用户会话** / `accel=1` ✓。
''')

app('CHANGELOG.md', '''### 2026-10-10（七十三期）— **A8 残余：导入进度反馈**（**v1.2.32 / 221**；「最近」核实证伪；进度窗口未取证）

1. **改码（FACT）**：Kotlin 同一 `pipocket/picker` 通道**双向**回推 —— `copyTree` 每 **25** 个文件在 UI 线程
   `invokeMethod("importProgress", {copied})`；Dart `WorkspaceManager.onImportProgress` + 幂等处理器；
   `dir_picker` 显示**不可点掉**的「正在导入…／已拷贝 N 个文件」（300ms 刷新，结束取消 timer 并解绑回调）。
   契约 `a8_import_progress_test` 17 条 ⇒ 逻辑测试 **45/45**；闸门 analyze 0 / 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.32。
2. **「最近」核实（FACT）**：dump 浏览器页可见 `最近：default / saf-import-test / Download` ⇒ 导入目录**本来就会进「最近」**
   （`setCurrentPath()` 已写 `_kRecent`）⇒ 先前 §23.7 的「不进最近」**登记有误，已更正**。
3. **未取证（如实）**：**进度弹窗真机截图未拿到** —— 三次尝试都卡在 **SAF 选择器残留态**（保留上次视图、目标名匹配不到），
   未到「允许」步、App 未回前台。**不声称 PASS**；下一步：先 `force-stop` 选择器再干净重跑，并考虑给
   `ACTION_OPEN_DOCUMENT_TREE` 加 `EXTRA_INITIAL_URI`（同时改善 UX 与自动化确定性）。
4. **App 回归**：装机后前台正常、**v1.2.32**、引擎运行中、**5 条用户会话**、`accel=1`；设备已彻底恢复。
5. 交付记录 [VERSIONS-v1.2.32.md](pipocket/releases/VERSIONS-v1.2.32.md)；证据 §28。

''')

sub('TODO.md', '- A8 小残余：大目录**进度条**、导入目录**进「最近」** —— 属体验打磨，可一并做或跳过。',
    '- **A8 残余（2026-10-10 更新）**：① **导入进度反馈** —— ✅ 已实现（原生每 25 文件回推 + 不可点掉的进度弹窗，契约 17 条，v1.2.32/221），'
    '但**真机进度窗口未取证**（SAF 选择器残留态三次未到「允许」）⇒ 下一步：先 `force-stop` 选择器再干净重跑，并考虑加 `EXTRA_INITIAL_URI`；'
    '② **导入目录进「最近」** —— ✅ **实测满足**（`最近 = default / saf-import-test / Download`）⇒ 先前登记**有误已更正**。',
    'TODO A8 残余更新')
print('\n共 %d 处' % N[0])
