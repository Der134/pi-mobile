# _scratch/PARTITION-MAP.md —— 打包后寻址表

> **用途**：`_scratch/` 已于 2026-10-06 **物理分区打包**。历史文档里的 `_scratch/<原路径>` 引用**仍然有效**——
> 按本表定位到归档包，**包内成员名 = 原相对路径**（正斜杠分隔）。
> **规模**：30,029 个文件 / 2.07 GiB → **9 个归档包 + 索引 + 审计链**（2026-10-06 实测 29 个文件 / 1.28 GiB；**文件数随新增而变，故不硬编码**）。
> **纪律**：只增不删；打包**先验证成员数 + 抽样哈希，再删原件**（验证不过则保留原件）。

---

## 1. 归档包清单（`archives/`）

| 包 | 文件数 | 大小 | 内容（原顶层） | SHA-256（前 16） |
|---|---|---|---|---|
| `evidence-packs.zip` | 1,329 | 144.3 MB | 各轮真机验收证据包：`tb81` / `tb86` / `ph` / `ph2` / `ph2v` / `ph3` / `ph3v` / `ph3c` / `ph-takeover` / `iss076` / `compact-probe` / `compactrun` / `verify` / `sessions*` / `rpc087` / `gitstage` 等 | `139EF5CF3FA2ED93` |
| `extracted-trees.zip` | 26,826 | 184.9 MB | 解包出来的依赖树与临时根：`pi-apk` / `pi0851` / `pi0871-apk` / `data` / `x2` / `t` / `pkg` / `fm` / `doc` / `include` / `export` / `sdk-meta` / `apkchk` / `b-*` / `bin_*` / `__pycache__` | `2E8B720BBC514B8D` |
| `loose-screenshots.zip` | 1,149 | 487.0 MB | 散落 `.png` 真机截图 | `4BA923737D736337` |
| `loose-binaries.zip` | 32 | 486.2 MB | 散落 `.tar` / `.tgz` / `.apk` / `.deb` / `.zip` / `.so` / `.xz` / `.gz` / `.3` / `.78` / `.dill` 下载物 | `BBD177F1CAFF452E` |
| `loose-logs.zip` | 260 | 5.0 MB | 散落 `.txt` / `.log` / `.jsonl` 命令输出与日志 | `704EBE79BD4704C0` |
| `loose-ui-dumps.zip` | 288 | 0.5 MB | 散落 `.xml` uiautomator dump | `03CB01F1FD56A469` |
| `loose-probes.zip` | 81 | 0.1 MB | **可复用探针脚本**：`.py` / `.mjs` / `.cjs` / `.sh` / `.dart` / `.java`（`probe-kimi.mjs`、`devtap.py`、`verify-parse.dart`、`verify-workspace.dart` …） | `A27CC02372FBBA6C` |
| `loose-misc.zip` | 31 | 2.2 MB | 其余散落文件（无扩展名等） | `AB286D4807F97219` |
| `loose-notes.zip` | 24 | 0.3 MB | 散落 `.md` 笔记（`archify-facts.md`、`ph_report.md`、`tb_layout_audit.md` …） | `09AC34802A9B7CDF` |
| **合计** | **30,020** | **1.28 GiB** | | |

> `archives/FILELIST.tsv`：30,020 行 `原相对路径 <TAB> 所在包`，供精确寻址。

## 2. 保持解包（未打包）的项 —— 只有 3 项

| 路径 | 为什么保留 |
|---|---|
| `standards-reorg/`（9 文件） | **活动审计链**：`00-SPEC.md`、`VERIFY-STALE.md`、`VERIFY-STALE-ADDENDUM.md`、`VERIFY-FINAL.md`、`notes-*.md`、`pack-scratch.ps1`；十文档与交付证据直接引用它 |
| `README.md` | `_scratch/` 的目录地图（本区入口） |
| `archives/` | 本次打包的产物 |

## 3. 寻址方法（三种）

**① 精确查（推荐）** —— 查 `archives/FILELIST.tsv`：
```powershell
Select-String -Path _scratch\archives\FILELIST.tsv -Pattern 'ph_report\.md'
```
> ⚠️ **读条目名一律用 .NET `ZipArchive` 或本 FILELIST**，**不要用 `tar.exe -tf` 的输出**：bsdtar 在本机把 UTF-8 条目名写进管道时会被误解码成 `U+FFFD`（本轮实测踩到，见 §5）。

**② 按规则推** —— 目录型看 §1「内容」列；散落文件按扩展名：
`.png`→`loose-screenshots`｜`.xml`→`loose-ui-dumps`｜`.txt/.log/.jsonl`→`loose-logs`｜
`.tar/.tgz/.apk/.deb/.zip/.so/.xz/.gz/.3/.78/.dill`→`loose-binaries`｜
`.py/.mjs/.cjs/.sh/.dart/.java`→`loose-probes`｜`.md`→`loose-notes`｜其余→`loose-misc`。

**③ 取出单个文件** —— 成员名 = 原相对路径，**必须用正斜杠**：
```powershell
tar.exe -xf _scratch\archives\evidence-packs.zip -C <目标目录> -- tb81/evidence2/b2_stats_ok.png
```
> ⚠️ 用反斜杠会报 `Not found in archive`（本轮实测踩过：首轮验证因此误判失败，见 §4）。

## 4. 校验记录（打包正确性）

| 检查 | 判据 | 结果 |
|---|---|---|
| 成员数守恒 | 各包「非目录成员数」= 打包前该类别文件数 | ✅ **9/9 全部相等**（30,020 / 30,020） |
| 抽样哈希 | 每包抽 1–3 个成员解出后 SHA-256 与原件比对 | ✅ 全部一致 |
| **先验证后删除** | 验证不过则不删原件 | ✅ **生效**：首轮 `evidence-packs` / `extracted-trees` 因**探针路径用了反斜杠**而误判失败 ⇒ **原件被保留、未删**；改用正斜杠复核通过后才删除 |
| 空目录清理 | 打包后清理空目录 | ✅ 清理 2,893 个 |
| 条目名完整性 | 全库条目名不得含 `U+FFFD` | ✅ 修复后 **0 个**（见 §5） |

## 5. 打包中发现的缺陷与修复（如实登记）

### 5.1 `evidence-packs.zip` 的 8 个中文条目名被写成 `U+FFFD`（**已修复**）

- **现象**：`ph3v/` 下 8 个含中文名的成员被 bsdtar 写成 `U+FFFD`，其中 `b2c_设置.xml` 与 `b2c_引擎.xml` 撞成同名 `b2c_????.xml`（内容不同：12,158 B vs 10,961 B）⇒ 解压时互相覆盖、其一无法按名取出。
- **根因**：bsdtar 在 Windows 上把 UTF-16 文件名转 UTF-8 写 zip 条目时丢失非 ASCII 字符（其余 8 个包 **0 个**非 ASCII 名，故未受影响）。
- **修复**：用 .NET `ZipArchive`（Update 模式）把这 8 个条目**按内容原样搬运**成正确名；**条目总数不变（1,412）**，8 个成员字节数逐一复核相等。
- **名字来源（已固化进本目录，不再依赖 `%TEMP%`）**：打包前清单已复制为 [`archives/evidence-packs.pre-pack.list`](archives/evidence-packs.pre-pack.list)（38,345 B / 1,329 行 / SHA-256 `58D97413…F95043`），含全部原始名（`b2b_nav_设置_0..4.xml`、`b2c_会话.xml`、`b2c_设置.xml`、`b2c_引擎.xml`）。其余 7 个类别清单同源固化为 `archives/*.pre-pack.list`（`extracted-trees` 用目录参数模式打包，无清单文件）。
- **两个撞名成员如何定案**（两条独立证据同向）：
  ① **码点序**：会话 U+4F1A < 引擎 U+5F15 < 设置 U+8BBE ⇒ 压缩包内顺序 会话(8,939) → 引擎(12,158) → 设置(10,961)；
  ② **内容相似度**：12,158 B 与已知 `b2c_engine.xml` 共享 **10** 个 UI 子串（与设置页仅 1 个）⇒ **12,158 = 引擎**、**10,961 = 设置**。
- **结论**：**8 个名字全部恢复，0 个残留 `U+FFFD`**；`FILELIST.tsv` 已用 .NET 重新生成（含正确中文名）。
- **教训**：`tar.exe -tf` 的输出**不能当作名字来源**（本机管道会误解码）；校验/建索引一律走 .NET `ZipArchive`。

### 5.2 已知断链（**非本次打包引入**）

- `pipocket/issues/INDEX.md:46` 引用的 `_scratch/tb81/evidence2/TASK7_REPORT.md` **打包前就不存在**——该目录实测只有 `b1_stats_fail.png` / `b2_stats_ok.png` / `b3_wide_fourcol.png` / `tools.ps1` 四个成员。
- `pipocket/*.md` 共 189 条 `_scratch/` 引用中，**47 条在打包前即已悬空**（独立复核取带扩展名的具体文件得 23 条子集，方向一致）。
⇒ 属历史记录问题，**不由打包造成**；已如实登记，**不擅自改写 `pipocket/`**（用户拍板「pipocket 零改动」）。

## 6. 规范依据（standards.txt）

用户要求「所有文件和文件夹也要按 standards 里的结构整理」+「物理分区打包」。`standards.txt` 只规定十文档布局，
其**分类原则**（按「这个坑以后应该怎么被利用」归类）被推广到证据区：**按用途分区 → 打包 → 留索引**，
使 `_scratch/` 从「30,029 个文件的平面堆」变成「9 个按用途命名的包 + 1 张寻址表」，同时**不丢任何证据**。
