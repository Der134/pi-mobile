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

## 23. 第十六批：A8 换实现落地并真机 E2E（v1.2.30 / 219）

### 23.1 为什么是「导入」而不是「直接授权」（FACT）

工作区必须是**真实文件系统路径**：引擎是 App 的**子进程**、做裸 FS I/O，SAF 的内容 URI + 一次性授权对 `open()`/`spawn` **无效**
（`lib/dir_picker.dart:3-11`）。⇒ 「SAF 单目录授权」在工作区场景不能按字面实现；可行替代 = **把选中的目录拷成真实路径**。

### 23.2 真机 E2E（平板；**全程未授「所有文件访问」**）

用 `appops set --uid com.pipocket.pipoc MANAGE_EXTERNAL_STORAGE deny` 构造真未授权态（`Uid mode: deny` ≠ per-op deny ——
只 `appops set` 不改 uid mode，`isExternalStorageManager()` 仍为 true，**这是本轮踩到的第一个坑**）：

| 步 | 结果（FACT） |
|---|---|
| ① 未授权态打开浏览器 | 横幅「尚未开启『所有文件访问』」+ **新入口「免授权：导入系统目录」**（`[1158,387,1570,507]`）✓ |
| ② 入口 → 二次确认 | 弹窗明示「免权限 / 一次性拷贝 / 不同步 / 同名整目录替换 / 上限 5000」✓ → 「开始导入」 |
| ③ SAF 选择器 | `com.google.android.documentsui/PickActivity` ✓；根目录被系统拦（「无法使用此文件夹」，Android 11+ 正常）|
| ④ 选目录 | 根视图滚到 **`Download`** → **`saf-import-test`** → 「使用此文件夹」 → 二次确认「要允许 PiPocket 访问…」→ **允许** ✓ |
| ⑤ 拷贝结果 | `imported/saf-import-test/{a.txt, b.txt, sub/c.txt}` **完整**；内容逐字 `alpha-1`/`beta-2`/`gamma-3`；`du` 两侧均 19 blocks ✓ |
| ⑥ App 接手 | 回前台**工作区已切到导入路径**（`工作区 · …/files/imported/saf-import-test`）并自动种会话 ✓ |
| ⑦ 负例 | `force-stop` 选择器 ⇒ 回 App 不建目录、不切工作区（取消语义）✓ |

### 23.3 现场恢复（FACT）

`appops --uid allow` 复原 ✓；用 **`/cd /storage/emulated/0/pi agent/default`**（本地命令、**不出网、零计费**）切回原工作区
（界面「正在进入工作区：…pi agent/default」）✓；删测试导入目录与夹具、删测试空会话（剩 **5 条用户会话**）✓；引擎运行 ✓；`accel=1` ✓。
手机 `3B1647011PA00000` 同步装 v1.2.30（数据保留）✓。

### 23.4 本轮踩坑（可复用）

1. **`appops set` ≠ 真未授权**：`isExternalStorageManager()` 看 **uid mode**，必须 `appops set --uid … deny`；
2. **工作区卡在不同布局的位置不同**：4 窗格（聊天页）在右栏 `[2495,950,3165,1260]`；引擎页下右栏被引擎页取代 ⇒ 用「含 `/storage` 且 clickable」的文本定位最稳；
3. **目录被删后工作区选择器打不开**（页面 bootstrap 失败）⇒ 恢复现场时用 **`/cd`** 更稳（本地命令、不出网）。
''')

app('CHANGELOG.md', '''### 2026-10-10（六十八期）— **A8 换实现落地：SAF 选目录 → 递归拷贝进 App 专属工作区**（**v1.2.30 / 219**，真机 E2E 通过）

1. **结论（FACT）**：工作区必须是真实路径 —— 引擎是 App 的子进程、做裸 FS I/O，SAF 的内容 URI + 一次性授权对 `open()`/`spawn` 无效
   （`lib/dir_picker.dart:3-11`）⇒ 「SAF 单目录授权」按字面不可行；可行替代 = **把选中目录拷成真实路径**。
2. **落地（零新依赖）**：Kotlin `ACTION_OPEN_DOCUMENT_TREE` + `takePersistableUriPermission` + `DocumentsContract` 递归拷贝到
   `<appExternal>/imported/<源目录名>/`（后台线程、上限 **5000** 文件、同名**整目录替换**、单文件失败跳过；
   **不引入 `androidx.documentfile`**）；Dart `WorkspaceManager.importDirectoryViaSaf()`（走既有 `pipocket/picker` 通道）；
   目录浏览器**未授权横幅**新增入口「免授权：导入系统目录」+ 二次确认弹窗（明示一次性拷贝/不同步/整目录替换/上限）。
3. **真机 E2E（FACT，平板，全程 `appops --uid MANAGE_EXTERNAL_STORAGE deny` 未授 all-files）**：入口出现 → SAF 选
   `Download/saf-import-test` → 拷贝结果 `{a.txt,b.txt,sub/c.txt}` **完整**、内容逐字一致、`du` 两侧一致 → 回前台**工作区已切换**并自动种会话；
   负例（`force-stop` 选择器）= 取消且不建目录 ✓。
4. **现场恢复**：`appops --uid allow` 复原；用本地命令 **`/cd …/pi agent/default`**（不出网、零计费）切回原工作区；
   删测试目录与会话（剩 5 条用户会话）；引擎运行；`accel=1`；手机同步装 v1.2.30。
5. **闸门**：`dart analyze` 0 / 逻辑测试 **43/43**（+`a8_saf_import_test` 23 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 平板 + 手机装机。
6. **残余**：大目录（>5000 文件）无进度条；导入目录不进「最近」；手机侧未复跑导入 E2E。决策留痕 [DECISIONS.md](DECISIONS.md) D24；
   交付记录 [VERSIONS-v1.2.30.md](pipocket/releases/VERSIONS-v1.2.30.md)；证据 §23。

''')

sub('TODO.md', '#### A8 · 「SAF 单目录授权」替代实现——📐 **设计定稿，待实现**（2026-10-10）',
    '#### A8 · 「SAF 单目录授权」替代实现——✅ **已实现并真机 E2E 通过（2026-10-10，v1.2.30 / 219）**\n'
    '> 方案 B 落地：SAF 选目录（`ACTION_OPEN_DOCUMENT_TREE` + 持久授权）→ `DocumentsContract` 递归拷贝到\n'
    '> `<appExternal>/imported/<名>/` → 设为工作区；**全程未授「所有文件访问」**（`appops --uid deny` 下验证）。\n'
    '> 残余：大目录无进度条、导入目录不进「最近」、手机侧未复跑 E2E。决策见 [DECISIONS.md](DECISIONS.md) D24。\n'
    '> （原设计稿保留）', 'TODO A8 结项')

sub('MEMORY.md', '- **内置 npm 的两条不变量**（2026-10-10 ISSUE-096/097，v1.2.23/24）：',
    '- **工作区「单目录授权」的正确形态**（2026-10-10 A8，v1.2.30）：引擎要**真实路径**（子进程裸 FS I/O），SAF 的内容 URI 无效\n'
    '  ⇒ 免「所有文件访问」的唯一可行做法是 **SAF 选目录 → 一次性拷贝进 `<appExternal>/imported/<名>/` → 设为工作区**\n'
    '  （Kotlin `DocumentsContract` 递归、上限 5000、同名整目录替换；UI 必须明示「不同步」）。\n'
    '- **内置 npm 的两条不变量**（2026-10-10 ISSUE-096/097，v1.2.23/24）：', 'MEMORY A8 口径')
sub('PROJECT.md', '- 交付装机（2026-10-10 **v1.2.24/213** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.24/213** ✅（覆盖安装，**数据保留**：引擎就绪、会话与主题保留）；',
    '- 交付装机（2026-10-10 **v1.2.30/219** 本轮 `adb` 实测）：**平板** `02888C1205441540` ✅ + **手机** `3B1647011PA00000` ✅\n'
    '  均 **v1.2.30/219**（覆盖安装、数据保留；手机从 v1.2.13/202 起连跳）；', 'PROJECT 装机 v1.2.30')
print('\n共 %d 处' % N[0])
