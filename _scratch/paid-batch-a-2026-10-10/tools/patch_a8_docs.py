import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def app(path, text):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + text)
    print('HIT   %-36s append' % path)
    N[0] += 1


def sub(path, old, new, tag):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-36s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
    print('HIT   %-36s %s' % (path, tag))
    N[0] += 1
    return True


app('pipocket/docs/progress.md', '''

---

## phase-143（2026-10-10）— A8 换实现：SAF 选目录 → 递归拷贝进 App 专属工作区（**v1.2.30 / 219**）

- **用户指令**：拍板「A8 尝试其他实现办法」。
- **结论（FACT）**：工作区必须是真实路径（引擎是子进程、裸 FS I/O；内容 URI 对 `open()`/`spawn` 无效，`dir_picker.dart:3-11`）
  ⇒ 「SAF 单目录授权」不能按字面实现，可行替代 = **把 SAF 选中的目录拷成真实路径**。
- **落地（零新依赖）**：Kotlin `Action_OPEN_DOCUMENT_TREE` + `takePersistableUriPermission` + `DocumentsContract` 递归拷贝到
  `<appExternal>/imported/<源目录名>/`（后台线程、上限 5000 文件、同名整目录替换）；Dart `importDirectoryViaSaf()`（走既有 picker 通道）
  + 目录浏览器**未授权横幅**里的入口「免授权：导入系统目录」与二次确认（明示一次性拷贝/不同步/整目录替换/上限）。
- **真机 E2E（FACT，平板，全程未授 all-files）**：`appops --uid deny` 构造未授权态 ⇒ 入口出现 ⇒ SAF 选
  `Download/saf-import-test` ⇒ 拷贝结果 `{a.txt,b.txt,sub/c.txt}` 完整、内容逐字正确、大小一致 ⇒ 回 App 工作区已切换 ✓；
  负例（force-stop 选择器）= 取消且不建目录 ✓。**现场恢复**：权限复原、`/cd` 切回 `pi agent/default`、清测试目录与会话（剩 5 条用户会话）、引擎运行、`accel=1`。
- 闸门：analyze 0 / 逻辑测试 **43/43**（+`a8_saf_import_test` 23 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 平板 + 手机均装机 1.2.30。
- 残余：大目录无进度条；导入目录不进「最近」；手机侧未复跑导入 E2E。
''')

app('pipocket/docs/acceptance.md', '''

## 49. A8 换实现（SAF 导入进 App 专属工作区）（phase-143，2026-10-10，v1.2.30 / 219）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 免「所有文件访问」可用 | 在 `appops --uid MANAGE_EXTERNAL_STORAGE deny` 下完成导入 | ✅ |
| 2 | 入口存在且语义明示 | 未授权横幅有入口 + 弹窗列「一次性拷贝/不同步/整目录替换/上限」 | ✅ |
| 3 | SAF 选目录可用 | 拉起 DocumentsUI、可选 `Download/saf-import-test` | ✅ |
| 4 | 递归拷贝正确 | `{a.txt,b.txt,sub/c.txt}` 存在、内容逐字一致、大小一致 | ✅ |
| 5 | 工作区切换 | 回前台后工作区 = 导入路径并自动种会话 | ✅ |
| 6 | 取消语义 | force-stop 选择器 ⇒ 不建目录、不切工作区 | ✅ |
| 7 | 零新依赖 | 未引入 `androidx.documentfile`（用 `DocumentsContract`） | ✅ 契约断言 |
| 8 | 上限保护 | `IMPORT_MAX_FILES = 5000`（UI 文案一致） | ✅ |
| 9 | 现场恢复 | 权限复原 + 工作区切回 + 测试物清理 + 引擎/旋转复核 | ✅ |
| 10 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机（平板/手机） | ✅ 43/43；`6A39C829…35EC` |
| — | **残余** | 大目录无进度条；导入目录不进「最近」；手机侧未复跑 E2E | ⚠️ 已登记 |
''')

# DECISIONS：A8 的方案选择留痕
app('DECISIONS.md', '''

## D24（2026-10-10）A8：工作区「单目录授权」用 **SAF 选目录 → 拷贝进 App 专属目录**，不改成内容 URI

- **背景**：用户要求「A8 尝试其他实现办法」（原诉求 = 免「所有文件访问」也能用任意目录）。
- **事实约束（FACT）**：工作区必须是**真实文件系统路径** —— 引擎是 App 的子进程、做裸 FS I/O；
  SAF 的内容 URI + 一次性授权对 `open()`/`spawn` **无效**（`lib/dir_picker.dart:3-11`，v1.2.24 已判定「按字面不可行」）。
- **决策**：保留 all-files 路径（任意目录、实时读写）；**另加**免权限替代 —— SAF 选目录后**一次性拷贝**到
  `<appExternal>/imported/<名>/` 并把它设为工作区（v1.2.30 / 219）。
- **代价（已在 UI 明示）**：不与源目录同步、占双份磁盘、大目录耗时、上限 5000 文件、同名整目录替换。
- **被否方案**：① 把内容 URI 直接当工作区（引擎读不了）；② 工作区 I/O 全面走 SAF + 私有副本（破坏「与在该目录新开 pi 等价」语义，AGENTS §5.1）。
''')
print('\n共 %d 处' % N[0])
