# F4（ISSUE-084）真机证据 — 资源页（技能 / 提示模板 / 主题，只读）

> 环境：Xiaomi Pad 7S Pro `02888C1205441540`（2136×3200 @400dpi，font_scale 1.0）；
> 装机 **v1.2.4 / 193**（覆盖安装，数据保留）；
> 产物 `pipocket-v1.2.4-arm64-release.apk` **72,248,402 B** sha256 `6536A7FF…C73FCC4`（v1.2.2 `5486018E…` ⇒ 不同）。
> ⚠️ **v1.2.3 / 192 是中间构建**：装机后即发现「主题条目跨目录时回落成 `<pihome>/themes/…` 假路径」缺陷，
> 已修 + 升版重建，**该产物已删除**（同 v1.1.14/126 的处置）。

## 1. 注入通道（为什么不用 App 私有目录）

App 私有目录（`/data/user/0/com.pipocket.pipocket/files/pihome`）release 包**无 `run-as`** ⇒ 从 adb 放不进文件。
本轮用的是**用户可见的既有通道**：设置页「扩展与技能」组的 `skills` / `prompts` / `themes` **路径列表**，
指向 `/sdcard` 下的样例目录（pi 侧 `getSkillPaths`/`getPromptPaths`/`getThemePaths` 会读这三个键，`settings-manager.js:839-866`）。
⇒ 全程**零模型调用**（页面注脚亦如此声明）。

## 2. 链路与结论（FACT）

| # | 步骤 | 证据 | 结论 |
|---|---|---|---|
| 1 | `skills=['/sdcard/Download/f4skills']`、`prompts=['/sdcard/Download/f4prompts']`、`themes=['/sdcard/Download/f4themes']` → 强制重启引擎 | `chk*.xml`（三项均 `1 项`） | 注入通道可用 |
| 2 | 打开「资源（技能 / 提示模板 / 主题）」 | `b_resources_clean.png` | **技能 1 / 提示模板 1 / 主题 1**，逐条与 pi 命令表对应：<br>`f4-demo-skill`（用户级 / `…/f4skills/skill-demo/SKILL.md`）、<br>`f4-demo-prompt`（用户级 / `…/f4prompts/f4-demo-prompt.md`）、<br>`f4-demo-theme`（**显式路径** / `…/f4themes/f4-demo-theme.json`）✅ |
| 3 | 点技能卡片 → 原文抽屉 | `c_skill_source.png` | 读到**真实文件内容**（frontmatter + 正文逐字），并显示 kind·scope、描述、完整路径 ✅ |
| 4 | 清空三个列表 → 重启引擎 | `e_empty.png` | 三节空态各自给出**该往哪放**的目录与命名规则（`<pihome>/skills/<名字>/SKILL.md`、`<pihome>/prompts/<名字>.md`、`<pihome>/themes`），主题节如实标注「App 不消费 / 对 App 是否生效**未经验证**」✅ |
| 5 | 设备还原 | `chk11`→`c3/c5/c7` | 三个路径列表回 **0 项**、`/sdcard` 样例目录已删、工作区未改动 ✅ |

**FACT（本轮发现并修掉的缺陷）**：v1.2.3 里主题条目**没有 `path`**（只从文件名构造），页面用
`'$_piHome/themes/${e.name}.json'` 兜底显示 ⇒ 当主题来自 `settings.themes` 显式目录时**显示了不存在的路径**
（真机实测：文件在 `/sdcard/Download/f4themes/`，页面却写 `/data/user/0/…/pihome/themes/`）。
修法：`themeEntriesFrom(..., dir: …)` 传入实际目录 ⇒ `path` 如实填出；未传 `dir` 时 `path=null`，
页面显示「（pi 未给出路径）」，**不再编造路径**（单测断言 `!hasPath`）。

## 3. 整页健康度（非白比，判据沿用 LESSONS L25）

| 截图 | 字节 | 非白比 | sha256 前 16 |
|---|---|---|---|
| `b_resources_clean.png`（**清单**：1/1/1） | 304,804 | 0.8107 | `e66a4d1e649c78a4` |
| `c_skill_source.png`（**原文抽屉**） | 379,177 | 0.9986 | `b3161ceeecbf6922` |
| `e_empty.png`（**空态**） | 381,810 | 0.8434 | `85be46aeed9a857a` |
| `a_resources.png`（v1.2.3 中间构建：**主题假路径**实证） | 401,127 | 0.6845 | `d4d7521068bfbd60` |

复算脚本 `metrics.py`（本目录）；全部 ≫ 0。

## 4. 样例 fixture（同源事实）

- `SKILL.md`（sha256 前 16 `FC4E0545C0ABEF1D`）：frontmatter `name: f4-demo-skill` +
  `description: …`，正文含标题与一句话 —— 命名符合 pi 规则（`^[a-z0-9-]+$`、description 必填）。
- `f4-demo-prompt.md`（`ECFFD4B29DCD97F3`）：frontmatter `description` + `argument-hint: <主题>`。
- `f4-demo-theme.json`（`EAEBC0EDCCF0B071`）：仅用于**存在性**展示（App 不消费主题文件）。
- 目录布局：`f4skills/skill-demo/SKILL.md`、`f4prompts/f4-demo-prompt.md`、`f4themes/f4-demo-theme.json`。

## 5. 过程中的坑（可复用）

1. **清空设置列表要「每步重新 dump + 校验编辑框」**：本轮第一次清理时按固定坐标连点，
   中途发生了页面跳转（一次点击落在「资源 … 查看 →」行）⇒ 三个列表**一个都没清掉**却以为清了。
   重做时改为「dump 确认对话框与编辑框内容 → 清空 → dump 校验 → 才点保存」（与 MEMORY §6 的 dump 纪律一致）。
2. **`input keyevent 123`(MOVE_END) + N 次 `keyevent 67`(DEL) 可清空多行输入框**（无需全选快捷键）。
3. 注入通道选 `/sdcard` 路径列表而不是往 App 私有目录塞文件 —— 后者在 release 包上从 adb **不可达**。

## 6. 本目录文件

- 截图 5 张（§3 表）+ `metrics.py`
- fixture：`SKILL.md`、`f4-demo-prompt.md`、`f4-demo-theme.json`（+ `f4skills/ f4prompts/ f4themes/` 目录布局）
- `ui1/chk1..chk11/c1..c8`：各步 `uiautomator dump`（含清单页 `chk7`、清空校验 `c3/c5/c7`）

## 7. 收尾复核：交付物副本损坏事故（FACT，2026-10-09）

收尾（提交文档前）按新规复核交付物时发现：`pipocket/releases/pipocket-v1.2.4-arm64-release.apk` **不是合法 zip**
（`zipfile.testzip()` → `BadZipFile`）。逐字节比对构建镜像：

```
len 72248402 72248402
diff bytes: 21786462
first 50331648   last 72248399          # 50,331,648 = 48 MiB 整
segments: 85993                          # 自 48 MiB 起至末尾全部不同
```

- **FACT**：副本与镜像**体积相同、mtime 相同**（`File.Copy` 保留源时间戳），但内容自 48 MiB 起不同；复制当场比对的哈希是对的。
- **FACT（三条反证 ⇒ 交付物本体无恙）**：① 构建镜像 `6536A7FF…73FCC4`、zip 合法（440 条目）；
  ② **设备实装 `base.apk` 拉回后同为 `6536A7FF…73FCC4`**、zip 合法；③ git 未跟踪该文件（`releases/*.apk` 已 ignore）。
- **处置**：从镜像重拷 → **双次读取复核**（间隔数秒两次 sha256 均一致）→ zip 校验通过；
  并顺带复核 v1.2.0 / v1.2.1 / v1.2.2 / v1.2.4：**哈希与记录一致、zip 全合法**。
- **UNKNOWN（根因）**：未复现。时间窗临近一次工具调用被中断 + adb daemon 重启，但不足以断言成因
  ⇒ 判定需要「同一路径大文件复制 + 监控」的专门实验。
- **规则化**：[AGENTS.md](../../AGENTS.md) §5.2「收尾必须复核交付物本身」+ [LESSONS.md](../../LESSONS.md) **L35**；
  交付记录 [VERSIONS-v1.2.4.md](../../pipocket/releases/VERSIONS-v1.2.4.md) §5 有完整账目。

**三处一致（本版交付判据）**：`releases` 副本 = 构建镜像 = 设备 `base.apk` = `6536A7FFF975459227196FEC7332C4D77630F647CD7B7022FC7541929C73FCC4`。
（设备拉回的对照件留在本目录 `device_base.apk`，已按 `.gitignore` 排除入库。）
