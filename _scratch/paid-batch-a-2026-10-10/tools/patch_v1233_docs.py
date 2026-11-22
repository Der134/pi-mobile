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

## phase-146（2026-10-10）— A8 进度反馈最终版 + `EXTRA_INITIAL_URI` 实验证伪回退（**v1.2.33 / 222**）

- **改码**：与 v1.2.32 相同的进度反馈（原生每 25 文件回推 + 不可点掉的进度弹窗）；**回退**了 v1.2.32 里加的
  `EXTRA_INITIAL_URI`（本机 MIUI DocumentsUI 不理会该 extra —— root URI 与文档 URI `primary:` 两种形式都停在选择器根层级、
  按钮显示「无法使用此文件夹」）⇒ 只留注释 + 契约断言（`不再挂 extra`、`回退留痕`）防复活。
- **闸门**：analyze 0 / 逻辑测试 **45/45**（契约 16 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机 1.2.33；
  App 回归：v1.2.33、引擎运行中、5 条用户会话、`accel=1`。
- **进度弹窗真机取证：未取证（如实）**。根因（FACT，证据 §29）：本机树选择器在根层级只暴露工具栏/表头为带标签节点，
  内容条目标签 `clickable=false`、可点容器无文本；坐标点击也不导航 ⇒ **节点式自动化不可达**；`EXTRA_INITIAL_URI` 又无效。
  导入链路本身在 v1.2.30 已有完整真机 E2E（§23）⇒ 功能未受影响，仅**弹窗截图**缺证据。
- **人工验证路径**（写进了 [VERSIONS-v1.2.33.md](../releases/VERSIONS-v1.2.33.md) §5）：导入数百文件的目录即可看到进度弹窗。
''')

app('pipocket/docs/acceptance.md', '''

## 52. A8 进度反馈（最终版）与选择器起点实验证伪（phase-146，2026-10-10，v1.2.33 / 222）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 原生回推 + Dart 收发 + 弹窗 | 契约断言（16 条） | ✅ |
| 2 | 选择器起点 extra 回退 | 实际调用已移除 + 源码留痕 + 断言防复活 | ✅ |
| 3 | 闸门 | analyze 0 / 45/45 / 单包构建 / 双读 + zip + 镜像一致 / 装机 | ✅ `7DAA0148…A1BD` |
| 4 | App 回归 | v1.2.33 / 引擎运行中 / 5 条会话 / 静置引擎页 / `accel=1` | ✅ |
| 5 | 「最近」含导入目录 | 浏览器页 dump | ✅（§28.2） |
| — | **进度弹窗真机截图** | 需人工触发（本机 DocumentsUI 不可节点自动化） | ⚠️ **未取证，不声称 PASS** |
''')

app('_scratch/paid-batch-a-2026-10-10/README.md', '''

---

## 29. 第二十二批：进度窗口取证尝试（**失败并定位根因**）+ `EXTRA_INITIAL_URI` 实验证伪回退（v1.2.33 / 222）

### 29.1 尝试记录（共 8 次，全部停在同一处）

`qh1` / `qj1` / `qk2` / `ql1` / `qm1`（含「先 force-stop 选择器」「长等待 10s」「文本优先→坐标兜底」「逐级进入」四种策略）
⇒ 每次都停在 **DocumentsUI 树选择器**：`ⓘ` 台面标题 = 设备名、按钮显示**「无法使用此文件夹」**（= 当前处于**不可选**的根层级）。

### 29.2 根因（FACT，节点与像素双证据）

- `ql1` dump：选择器**各层容器 box = 全屏**且 `clickable=false`；带标签的只有工具栏（`显示根目录`/`新建文件夹`/`排序方式…`/`更多选项`）
  与表头（`名称/升序/类型/大小`）；内容条目（根条目、文件夹行）**标签节点 `clickable=false`**。
- `ql2` 探针：点「显示根目录」后**一度**出现 72 个带标签节点（含 `Xiaomi Pad 7S Pro 12.5`、`移动硬盘`、文件行）
  ⇒ 说明**列表加载完成后**语义树是丰富的；但**可点容器无文本、且按标签坐标点击不导航** ⇒ 自动化仍不可控。
- `qm1`（长等待 10s + 文本优先 + 坐标兜底）：仍停在根层级。
- **对照**：`EXTRA_INITIAL_URI` 的 **root URI** 与 **文档 URI（`primary:`）** 两种形式都试过 ⇒ 视图**完全相同** ⇒ 该 extra 在本机 MIUI **不生效**。

### 29.3 处置（按"外科手术 + 不留投机代码"）

- **回退** `EXTRA_INITIAL_URI`（v1.2.33 重打包）：源码留注释说明证伪结论；契约断言 `!kt.contains('putExtra(')`
  + `kt.contains('已回退')` **防将来顺手加回去**。
- **未受影响**：导入链路本身在 v1.2.30 已完成完整真机 E2E（§23：内容逐字一致、`du` 一致、取消负例）。
- **遗留**：进度弹窗的**真机截图**需人工触发（[VERSIONS-v1.2.33.md](../../pipocket/releases/VERSIONS-v1.2.33.md) §5 给了 30 秒路径）。

### 29.4 过程中踩到的两个工具坑（已升级为 LESSONS L55）

1. **`adb shell sh -c '<cmd>'` 会被 adb 拆参** ⇒ 设备端 `sh -c i=1` 成一条、`while` 变孤立命令（`syntax error: unmatched 'while'`），
   夹具**从没生成对**（旧脚本读到的「38 个」是历史残留）。正确做法：**整条命令作为单个参数**传给 `adb shell`。
2. **PowerShell 内联 python 会被插值**（`$(...)`、`$i` 在 pwsh 层先展开，报 `i+1: not recognized`）⇒ 含 `$`/引号/括号的脚本
   **一律落盘为 .py 文件再执行**（本环境第 4 次踩到，前 3 次已在 L41–L43 记录同类）。
''')

app('CHANGELOG.md', '''### 2026-10-10（七十四期）— **A8 进度反馈最终版 + `EXTRA_INITIAL_URI` 实验证伪回退**（**v1.2.33 / 222**；进度窗口不可自动化取证）

1. **回退实验代码（FACT）**：v1.2.32 里加的 `Intent.EXTRA_INITIAL_URI`（root URI 与文档 URI `primary:` 两种形式都试过）
   在本机 MIUI 的 DocumentsUI 上**完全不生效**（视图不变、停在选择器根层级、按钮显示「无法使用此文件夹」）⇒ 按
   「只留能追溯的改动」**移除**，源码留注释 + 契约断言（`不再挂 extra`、`回退留痕`）防复活。
2. **进度窗口取证结论（如实）**：8 次尝试（force-stop 选择器 / 长等待 / 文本优先→坐标兜底 / 逐级进入）**全部失败**；
   根因（FACT，§29）：本机树选择器在根层级只把工具栏/表头暴露为带标签节点，**内容条目标签 `clickable=false`、可点容器无文本、
   坐标点击不导航** ⇒ 节点式自动化不可达。**不声称 PASS**；导入链路本身在 v1.2.30 已有完整真机 E2E（§23）。
   人工验证路径已写入 [VERSIONS-v1.2.33.md](pipocket/releases/VERSIONS-v1.2.33.md) §5。
3. **闸门**：analyze 0 / 逻辑测试 **45/45**（契约 16 条）/ 单包构建 / 产物双读 + zip + 镜像一致 / 装机；
   App 回归：v1.2.33、引擎运行中、**5 条用户会话**、静置引擎页、`accel=1`。
4. **两条工具规则入 [LESSONS.md](LESSONS.md) L55**：① `adb shell` 必须**整条命令作单参数**（否则 `sh -c` 被拆参，夹具静默不全）；
   ② 含 `$`/引号/括号的 python **必须落盘为 .py** 再跑（PowerShell 内联插值，本环境第 4 次）。
5. 交付记录 [VERSIONS-v1.2.33.md](pipocket/releases/VERSIONS-v1.2.33.md)；证据 §29。

''')

l55 = '''

## L55 两条工具规则：`adb shell` 单参数传整条命令；含 `$`/引号的 python 必须落盘（2026-10-10，A8 取证）

- **FACT（坑 1）**：写 `subprocess.run([ADB,'-s',SER,'shell','sh','-c','i=1; while …'])` 时，adb 会把多个参数**拼成命令行**再交给设备 sh，
  于是 `sh -c i=1` 成了一条、`while …` 变成**孤立命令**（设备回 `sh: syntax error: unmatched 'while'`）⇒ 循环**从未执行**，
  而我的脚本只校验了「数量」——恰好读到**历史残留**的 38 个文件，连续两次误判夹具"生成成功"。
  **规则**：给设备跑复合命令时，**整条命令作为一个参数**传 `adb shell`（`[ADB,'-s',SER,'shell','i=1; while …; done']`），
  并在生成后**同时校验数量与内容样本**（`cat h7.txt` 应为 `line-7`）。
- **FACT（坑 2）**：PowerShell 里内联 `python -c "…$i…$(…)…"` 会被 **pwsh 先插值**（报 `i+1: not recognized as a name of a cmdlet`），
  python 收到的是残缺代码；本环境已第 4 次踩到（见 L41–L43 同类）。
  **规则**：凡脚本含 `$`、引号、括号、正则，**一律写成 `.py` 文件再执行**；`pwsh` 只用来起进程。
- **附带事实（自动化边界）**：本机 MIUI 的 DocumentsUI **树选择器**在根层级只把工具栏/表头暴露为带标签节点，
  内容条目 `clickable=false`、可点容器无文本、坐标点击不导航；`Intent.EXTRA_INITIAL_URI`（root/文档 URI 两种）**都不生效**
  ⇒ **该选择器不可节点式自动化**：涉及它的 E2E 要么人工验证，要么上图像识别（成本高）。已在 [TODO.md](TODO.md) 登记。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l55)
print('HIT   LESSONS.md       L55')
N[0] += 1
print('\n共 %d 处' % N[0])
