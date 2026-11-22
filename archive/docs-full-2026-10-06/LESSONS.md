# LESSONS.md —— 踩坑后得到的经验

> **本文件 = 经验层**：记录「这次做任务学到了什么，以后遇到类似问题应该怎么做」。
> 分工：以后绝对不能再犯的规则 → [AGENTS.md](AGENTS.md)；具体故障怎么排查 → [TROUBLESHOOTING.md](TROUBLESHOOTING.md)；
> AI 失败复盘 → [FAILURES.md](FAILURES.md)；长期架构决策 → [DECISIONS.md](DECISIONS.md)；
> 项目是什么 → [PROJECT.md](PROJECT.md)；长期知识 → [MEMORY.md](MEMORY.md)；下一步 → [TODO.md](TODO.md)。
> 规范来源：用户提供的 `standards.txt`（原件在工作区**外**：`C:\Users\12648\Desktop\standards.txt`），
> 原文逐字归档于 [archive/standards-原文-2026-10-06.txt](archive/standards-原文-2026-10-06.txt)。
>
> **一句话**：LESSONS.md 是「我学到了什么」，[AGENTS.md](AGENTS.md) 是「以后绝对不能再犯什么」。
> 当某条教训被证明会重复发生时，必须把它从本文件**升级**成 AGENTS.md 的规则。

## 怎么用这份文件

每条 Lesson 固定五节：`### 问题` / `### 结果` / `### 原因` / `### Lesson` / `### 以后`
（小节名逐字取自 standards.txt §1 的模板）。每条末尾给 `（来源：…）`；
来源只写**真实存在**的文件:行号 / issue 编号 / commit 哈希（commit 哈希均可在 `pipocket/.git/logs/HEAD` 复核）。

## 索引

| # | 一句话 | 相关文档 |
|---|---|---|
| L1 | 错误必须显式处理，不能靠「内容非空」隐式判成功 | [FAILURES.md](FAILURES.md) F-001/F-017 |
| L2 / L3 | 解析输入要保守优先；写测试要先让测试失败 | [FAILURES.md](FAILURES.md) F-002；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4 |
| L4 | 假 key 本地复现比真机截图瞎试快一个数量级 | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T5 |
| L5 / L6 | 验收不能看模型自己的话；「某功能一直没用过」最危险 | [FAILURES.md](FAILURES.md) F-003 |
| L7 | 现象为真 ≠ 归因成立：判据本身也可能是错的 | [FAILURES.md](FAILURES.md) F-010/F-011 |
| L8 | `flutter test` 起不来 ⇒ 逻辑抽成无 flutter 依赖的纯 dart | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4 |
| L9–L11 | 坐标取 uiautomator、每次点击前重新 dump、截图才是渲染 oracle | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T3 |
| L12 | 前台 Service ≠ 免死金牌 | [DECISIONS.md](DECISIONS.md) |
| L13 | SELinux 的 execve 检查在 shebang 解析之前 | [FAILURES.md](FAILURES.md) F-006 |
| L14 / L15 | 构建必须前台跑且分两条命令；交付物对账不必重打 | [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1/T2 |
| L16 | 文档会自己漂移：双源必漂、单文件也会自相矛盾 | [FAILURES.md](FAILURES.md) F-013/F-019 |
| L17 | 别照抄文档里的架构图：README 的 WS/REST 桥是 v1 遗留 | [DECISIONS.md](DECISIONS.md) |
| L22 | 转引的证据必须回源验证：结论可转引、行号必须回源 | [AGENTS.md](AGENTS.md) §5.3 |
| L23 | 归档/交付的完整性判据是逐字节哈希，不是「看着一样」 | [AGENTS.md](AGENTS.md) §5.3 |

---

## L1 错误必须显式处理，不能靠「内容非空」隐式判成功

### 问题
用户报「kimi 无法对话、deepseek 可以」。第一反应是查 kimi 的 key 与端点。

### 结果
不是 kimi 的问题、也不是 key 的问题：**任何供应商**的 401/402/429/5xx/网络错误都会被静默丢弃，UI 上什么都不显示。
本项目自评「最严重的 bug」。

### 原因
pi 的失败事件形状是 `message_end` + `content: []`（空数组）+ `stopReason: 'error'` + `errorMessage: "<原始错误>"`；
而收尾代码写的是 `if (msg.blocks.isNotEmpty) _msgs.add(msg)` ⇒ blocks 为空 ⇒ **整条错误被丢弃**。
按「内容是否为空」决定是否入库，等于把所有错误分支交给一个与错误无关的条件。

### Lesson
- 判「成功/失败」必须读**显式的成功位或错误字段**（`errorMessage != null || stopReason == 'error'`），
  不能用「内容非空」这类间接信号代替。
- 原始错误必须附在末尾、绝不吞掉；能给出可执行下一步的，映射成动作行（401 重录 Key 并重启引擎 / 402 充值 /
  429 稍后重试 / 5xx 换供应商 / 超时查网络与 Base URL）。
- 同一个「不检查 `success`」的错误在本项目出现了**至少两次**（另一次是 compact 假回执，见 [FAILURES.md](FAILURES.md) F-017）
  ⇒ 它已经不是偶然，而是模式。

### 以后
新增任何 RPC 分支时，先问「**失败长什么样**」，并让失败路径有 UI 可见的出口。
（来源：根 `项目记忆.md:438-462`；commit `e2655fe`（phase-19）；`.workbuddy/memory/MEMORY.md:121-122`；
[FAILURES.md](FAILURES.md) F-001、F-017）

---

## L2 解析用户输入要保守优先：宁可原样返回，也不要「智能」改写

### 问题
修剪贴板导入 API key 时，顺手用 `split('=').last` 剥掉 `KEY=` 前缀。

### 结果
`sk-abc=def` 这类**含 `=` 的合法 key 被截断成 `def`** —— 引入了一个会破坏有效凭证的新 bug。

### 原因
「剥前缀」的直觉假设了「`=` 只出现一次且一定在开头」；base64 风格 key 不满足这个假设。
无条件取 `.last` 让**非法输入的容错**变成了**合法输入的破坏**。

### Lesson
- 解析要**保守优先**：不确定就原样返回，让下游去报错，而不是替用户猜。
- 只剥**明确认识**的前缀（`export ` / 已知键名 + `=`），其余一律不改写。

### 以后
写解析器先列「哪些输入是合法的」，再列「哪些要改写」；两组有交集时，改写必须能证明不破坏合法输入。
（来源：根 `项目记忆.md:485-538`；commit `94baa2b`（phase-20）；18 用例断言脚本 `_scratch/verify-parse.dart`）

---

## L3 写测试要先让测试失败

### 问题
第一版正则写完看着「没问题」。

### 结果
测试抓出两个反直觉缺陷：`foo=bar` 被误剥、`export KEY=v` 反而没剥。这两个都不是靠读代码看出来的。

### 原因
正则的边界行为无法靠肉眼推演；只有把**正例与反例**同时写成断言，错误假设才会暴露。

### Lesson
「先写会失败的断言，再让它变绿」不是形式主义 —— 它是唯一能证伪「我觉得对」的手段。

### 以后
任何解析/映射/状态机改动，先补**反例断言**（合法值不该被改、非法值不该静默通过），再改实现。
（来源：根 `项目记忆.md:537-538`）

---

## L4 假 key 本地复现：比真机截图瞎试快一个数量级

### 问题
「某供应商不能用」这类问题，在真机上只能看到「发出去了、没反应」。

### 结果
解 APK 内 `app/assets/engine/pi.tgz` + 用 managed node 起真 RPC + 假 key 跑一次，
**直接拿到原始事件 JSON**，一次定位到根因（见 L1）。

### 原因
真机链路上有 5 层（UI → RPC 帧 → 引擎 → provider → 回程），截图只能看到最后一层的**表象**；
本地探针把中间层全部变成可读文本。

### Lesson
- 排查供应商/协议类问题：**先本地复现拿到原始报文**，再去真机验 UI。
- 假 key 通常就够 —— 错误路径与真 key 相同，且**不需要用户交出凭证**（见 [DECISIONS.md](DECISIONS.md) 安全约定条）。

### 以后
遇到「UI 没反应」先问：能不能本地起真引擎、打印原始帧？能就不要先上真机。
（来源：根 `项目记忆.md:443-449`、`:472-476`；`.workbuddy/memory/MEMORY.md:130-134`；脚本 `_scratch/probe-kimi.mjs`）

---

## L5 验收不能看模型自己的话

### 问题
验收 ISSUE-021 的 bash 工具链时，看到模型回复里有 `Output: hello-pocket-99` 就判了 PASS。

### 结果
**误判**：内置 bash 实际一直是坏的（`libiconv.so` 错命名），工具卡实时输出也从不上屏。
两个 bug 互相掩盖了好几个 phase。

### 原因
模型的回复是**它自己说的话**，不是工具真的跑过的证据。工具的原始输出才是。

### Lesson
- 验收要看**证据链的源头**：UI 里的工具卡原始输出，或引擎原始事件 JSON。
- 模型转述、摘要、复述一律**不构成证据**。

### 以后
任何「工具真的执行了」的结论，必须能指向一份**非模型生成**的产物（工具卡 dump / 原始帧 / 设备端文件）。
（来源：根 `项目记忆.md:856-865`、`:881-885`；commit `984c265`（phase-44）；
`pipocket/issues/ISSUE-021.md` 顶部更正；[FAILURES.md](FAILURES.md) F-003）

---

## L6 「某功能一直没用过」是最危险的状态

### 问题
工具卡输出坏了很久，没人发现。

### 结果
它把 bash 坏掉这件事**一起掩盖了** —— 两个缺陷互为掩护，跨多个 phase 未被察觉。

### 原因
一条链路上有两个独立缺陷时，后一个的失败会被前一个的沉默吸收；「没人报错」不等于「没问题」。

### Lesson
「从来没人用过」的功能 = 零覆盖区，**风险高于已知的坏功能**（坏功能至少有反馈）。

### 以后
排查时要主动找「**从来没被验证过的路径**」；修好观测面（让输出能上屏）之后，隐藏缺陷会立刻自己现形。
（来源：根 `项目记忆.md:856-861`、`:884-885`）

---

## L7 现象为真 ≠ 归因成立：判据本身也可能是错的

### 问题
ISSUE-075「引擎运行中单击会话行无反应」用判据「点击前后 uiautomator dump 字节数完全相同 ⇒ 确认缺陷」。

### 结果
**现象为真、判据不成立**：会话列表的「当前会话」标记是**纯颜色高亮 + 左侧 accent 边**，
uiautomator 的 dump **看不到颜色变化** ⇒ 该判据根本测不到高亮是否移动。
ISSUE-076「引擎页回不了顶」同理**被证伪**：正常手势可一路回顶（到顶 dump 与启动态逐字节相同），
真实机制是同轴嵌套滚动被内层吃掉，且原记录 10 次尝试中 **9 次方向就是错的**。

### 原因
判据是「用某个可观测量代理某个不可观测量」。代理关系不成立时，判据会给出**看起来确定**的错误结论。
两次事故的共同点：判据都建立在「字节数/dump 差异」上，而**真实信号不在 dump 里**。

### Lesson
- 下结论前先验证**判据本身**：它测的是我想测的东西吗？有没有可能目标信号根本不进入这个观测量？
- 现象（体感）与归因（机制）要分开写；归因错了不代表现象是假的，反之亦然。

### 以后
任何「确认缺陷 / 确认修复」的判定，必须能回答一句：**如果结论是错的，这个判据会怎么表现？**
答不出就换判据（截图、原始帧、代码契约测试）。
（来源：`pipocket/issues/ISSUE-075.md:30-33`、`:88-98`；`pipocket/issues/ISSUE-076.md:5-9`、`:18-58`；
`pipocket/issues/INDEX.md:208-209`；[AGENTS.md](AGENTS.md) §5.3；[FAILURES.md](FAILURES.md) F-010、F-011）

---

## L8 `flutter test` 在本机起不来 ⇒ 把要断言的逻辑抽成无 flutter 依赖的纯 dart

### 问题
想给聊天状态机、key 解析、工作区路径写单测。

### 结果
`flutter test` 在本机环境**起不来**（`Unable to connect to flutter_tester process`，WebSocket upgrade 失败）。

### 原因
flutter_tester 的 WebSocket 通道在本机环境建立不起来 —— 环境问题，不是测试写法问题。

### Lesson
不要与工具链对抗，改变**代码形状**去适配可用的验证手段：
把需要断言的逻辑抽成**不 import flutter** 的纯 dart 文件，用 `dart run` 直接跑断言脚本。

### 以后
新增逻辑时先判断「它能不能不依赖 flutter」；能就抽出来放进 `app/test/logic/`，
由 `pipocket/tools/run-logic-tests.ps1` 统一跑（当前基线 **24/24**）。
（来源：根 `项目记忆.md:426-427`、`:520-521`、`:658-663`、`:679-680`；commit `9fb0687`（phase-32）；
`pipocket/docs/acceptance.md:99`；[AGENTS.md](AGENTS.md) §5.3；[TROUBLESHOOTING.md](TROUBLESHOOTING.md) T4）

---

## L9 点按坐标一律从 uiautomator 取，绝不目测截图

### 问题
按截图目测点击目标位置。

### 结果
点 `1889,232` 点空了，真实坐标是 `1889,612`。

### 原因
截图是**缩放后的 720 宽**，与设备真实坐标空间不是同一套；目测必然引入缩放误差。

### Lesson
截图是**看渲染结果**的 oracle，**不是取坐标**的 oracle。坐标只能来自 `uiautomator dump` 的 `bounds`。
且 `uiautomator` 报的就是屏幕坐标，**不需要换算**。

### 以后
真机自动化固定两步：先 dump 取 bounds，再按 bounds 点。绝不写「目测得到的数字」。
（来源：根 `项目记忆.md:423-425`；`.workbuddy/memory/MEMORY.md:105-109`）

---

## L10 每次点击前必须重新 dump

### 问题
用上一次 dump 的坐标连续点击。

### 结果
点不中：设备会旋转/进自由窗口，**坐标空间随时变** —— 实测同一按钮 x 从 1951 变成 2953（超过旧屏宽 2136）。

### 原因
坐标是「某一时刻的布局快照」，不是稳定标识；把快照当常量用，布局一变就失效。

### Lesson
「重新 dump」是唯一纪律；按 `content-desc` 定位（`_scratch/devtap.py`）比缓存坐标更稳。

### 以后
任何多点位脚本，每步操作前重新取一次坐标。
（来源：`.workbuddy/memory/MEMORY.md:105-109`）

---

## L11 uiautomator 看不到全部文本 ⇒ 截图才是可靠 oracle（但坐标仍取 uiautomator）

### 问题
想用 dump 断言某段文字渲染出来了。

### 结果
uiautomator 对**部分 Flutter Text（小字号/行内）不给 `content-desc`** ⇒ dump 里查不到，但屏幕上确实有。

### 原因
Flutter 自绘文本与 Android 无障碍树的映射不完整；dump 是**子集**，不是屏幕的完整投影。

### Lesson
两种 oracle 分工明确：**截图判「渲染成不成立」，uiautomator 判「坐标在哪」**。
反过来用会同时得到假阴性与假阳性。

### 以后
验收 UI 渲染时先截图；需要程序化字符串比对时，只在 dump **确实包含**该节点时才用它。
（来源：根 `项目记忆.md:221`；`.workbuddy/memory/MEMORY.md:110`；`pipocket/issues/ISSUE-075.md:93-96`）

---

## L12 前台 Service ≠ 免死金牌

### 问题
以为挂了前台 Service 就不会被系统杀。

### 结果
ColorOS 实测：**未加白时切后台约 26 秒**被系统 `o-stop` 杀掉；前台 Service 不豁免。

### 原因
`o-stop` 由 **Activity 失去前台**触发，与 Service 级别无关。保活取决于厂商电池白名单，不是 Android 组件级别。

### Lesson
保活要三层一起做：**电池白名单引导 + 持久化标记 + 崩溃自愈**；不能只靠前台 Service。

### 以后
换 ROM 必须重新实测保活（各家省电策略不同，不能推断）。
（来源：根 `项目记忆.md:1089-1124`、`:1116-1124`；commit `ea536c2`（phase-49）；`pipocket/issues/ISSUE-050.md`；
`pipocket/docs/acceptance.md:201-202`）

---

## L13 别想当然：SELinux 的 execve 检查在 shebang 解析之前

### 问题
ISSUE-048 用户拍板方案 A（资产里补 git），预期「把真二进制放进 App 私有目录就能跑」。

### 结果
**NO-GO，全量回滚**：真二进制进不了 jniLibs 的确切名；私有目录里的 wrapper 脚本也被 SELinux 拒 exec。

### 原因
SELinux 的 `execve` 检查发生在 **shebang 解析之前**，检查的是**被 exec 的那个文件** ⇒
即使 wrapper 内容是 `exec /path/to/libnode.so ...`，wrapper 本身先被拒。
（后来 bash 里可用 node 是靠 shell **函数**转发，不是 PATH 垫片脚本 —— 同一个教训的正解。）

### Lesson
平台安全策略的**判定顺序**比「逻辑上应该可行」更重要；先查「哪一步先被拦」，再设计绕法。

### 以后
任何涉及 App 私有目录可执行文件的方案，先做**最小真机探针**验证可 exec，再谈产品化。
（来源：根 `项目记忆.md:999-1013`、`:1026-1032`；commit `a88851e`（phase-48）；`pipocket/issues/ISSUE-048.md`；
`pipocket/docs/acceptance.md:129-131`；[FAILURES.md](FAILURES.md) F-006）

---

## L14 构建必须前台跑，且 `robocopy` 与 `flutter build` 必须分两条命令

### 问题
把「同步镜像 + 构建」合成一条命令、或放进后台任务跑。

### 结果
三种死法：① 合成一条会以 **`2m1s` 静默死掉**（日志停在第一行、无报错、连 `EXIT` 行都没写）；
② 后台跑（`run_in_background`）会被 **~2 分钟看门狗掐掉**（日志停在 tree-shaking 之后、无错误输出、
`Duration` 恰好 `2m1s`）；③ kotlin-dsl accessors `.lock` 报「拒绝访问」（换全新 `GRADLE_USER_HOME` 也一样）。

### 原因
后台任务容器会干扰 JVM 的 FileLock / 句柄；~2 分钟看门狗是硬时限。这不是 Gradle 的问题，是执行环境的问题。

### Lesson
- 构建**一律前台**跑；`robocopy` 与 `flutter build` **分成两条命令**。
- 失败先**直接重试一次**（第二次通常成功），不要先怀疑代码。

### 以后
见 [TROUBLESHOOTING.md](TROUBLESHOOTING.md) T1 的完整 Runbook（含 keystore 前置检查与可用命令）；
镜像目录构建的来由见 [DECISIONS.md](DECISIONS.md) 的镜像目录决策条。
（来源：根 `项目记忆.md:131-135`、`:140-146`、`:171-175`；`.workbuddy/memory/MEMORY.md:79-90`；
[AGENTS.md](AGENTS.md) §5.2）

---

## L15 「交付物是否追平代码」不必重打验证

### 问题
想确认 `releases/` 里的 APK 是否包含最新代码改动。

### 结果
不必重打：**反查产物特征**即可对账 —— 查特定字符串、`assetVersion`、残留文件是否在包内。

### 原因
构建产物是可被解剖的：源码改动会留下可观测痕迹（字符串/资产版本/文件存在性）。
对账的对象是「**用户拿到的那份 APK**」，不是 HEAD。

### Lesson
「产物 ↔ HEAD 对账」是一个**可离线完成的检查**，不需要再花 6 分钟构建。
（注意：这只是必要条件 —— 反查通过不代表全部改动都在，重大交付仍应重打。）

### 以后
交付前固定跑一次产物特征反查；`pipocket/docs/acceptance.md` §4 的构建台账就是对账记录。
（来源：根 `项目记忆.md:1051-1053`、`:1077-1078`；`pipocket/docs/acceptance.md:87`）

---

## L16 文档会自己漂移：双源必漂、单文件也会自相矛盾

### 问题
进度同时写根 `项目记忆.md` 与 `pipocket/docs/progress.md`。

### 结果
- **双源漂移**：`progress.md` 表头写 phase-84 / v1.1.7，根记忆停在 phase-76，实际已到 **phase-86 / v1.1.10**。
  **本次十文档整理就是被这个漂移直接触发的。**
- **单文件内自相矛盾**（更隐蔽）：`pipocket/issues/INDEX.md:205` 记 ISSUE-072「未修」，
  而 `pipocket/docs/acceptance.md:225` 与 `ISSUE-072.md` 正文都记**已修 + 真机 PASS**；
  同一份 `acceptance.md` 内部，`:35` 写资产 = 5、`:101` 又写「assetVersion 5→6」。

### 原因
- 同一事实有两个写入点 ⇒ 任何一次只更新一边都会产生分歧；分歧不会自愈，只会累积。
- 「未修 / 待拍板 / 状态不明」这类**无时点的状态标记**不会自动过期：改完之后没人回头改标记。

### Lesson
- 「**单一权威源**」不是洁癖：进度只写 [CHANGELOG.md](CHANGELOG.md)（+ `pipocket/docs/progress.md` 作过程明细），
  其他文档只**指针引用**、不复制。
- 状态标记必须带**时点**，且只有五档：**未修 / 已修 PASS / 已定性非缺陷 / 已证伪 / 不可判定**；
  避免「待拍板 / 状态不明」这类模糊词再次漂移。

### 以后
新增任何「状态/进度/版本」字段前，先确认它已有唯一权威位置；没有就先建，不要并行维护。
改完状态后，**回头把旧标记一起改掉**（含同一文件的前后段）。
（来源：根 `项目记忆.md:1044-1048`、`:1459-1461`；`pipocket/docs/acceptance.md:225`、`:35`、`:101`；
`pipocket/issues/INDEX.md:205`；`_scratch/standards-reorg/VERIFY-STALE.md` A-01/A-02/A-20/A-23；
[AGENTS.md](AGENTS.md) §5.5）

---

## L17 别照抄文档里的架构图

### 问题
`pipocket/README.md` 的架构图里画着 `UI <-- WS/REST 127.0.0.1 --> BR["内嵌桥接（node，绑 127.0.0.1）"]`，
看起来 App 与引擎之间是一条本地 WebSocket/REST 桥。

### 结果
**与代码现状冲突**：B1 纯本机实现**没有网络端口**。Dart 侧用 `Process.start` 直接拉起 `libnode.so`
执行 pi `cli.js … --mode rpc`，**命令写子进程 stdin、事件读子进程 stdout，按行 JSONL 收发**。
那张图是 v1「遥控电脑」架构的遗留（远程桥接早已降级为可选、二维码/配对已移除）。

### 原因
架构图比代码更容易「留在原地」：代码改了，图没人回头改。文档的**权威性低于代码**。

### Lesson
架构类结论**以代码为准**，文档只作索引。发现图与代码冲突时，**先信代码**，再把图标注为历史遗留。

### 以后
引用 README/PRD 的架构图前先核对实现（此处：`app/lib/engine_service.dart` 的 `Process.start` + `--mode rpc` 路径）；
两条执行通道的边界见 [AGENTS.md](AGENTS.md) §5.1 与 [DECISIONS.md](DECISIONS.md) 的通道分离决策条。
（来源：`pipocket/README.md:59-72`；`.workbuddy/memory/MEMORY.md:36-37`；
`_scratch/standards-reorg/VERIFY-STALE.md` A-07；`pipocket/README.md:32`、`:76`）

---

## L22 转引的证据必须回源验证：结论可以转引，行号必须回源

### 问题
写 L17 时直接引用了 `_scratch/archify-facts.md` 转引的一组 `engine_service.dart` 行号（`:262-278` / `:422-452` / `:475-488`），用来支撑「无端口无桥、`Process.start` + `--mode rpc`」这个结论。
### 结果
**这组行号全部对不上**：`:262` 实为 `_ensureShellPath` 的**调用点**、`:476` 是其**定义** —— 它们指向的是 shell PATH 注入，与「进程启动 + RPC 帧」毫无关系。若照抄进文档，读者按行号去核对会读到完全无关的代码，**结论对、证据错**。
### 原因
`_scratch/` 是**历史采集底稿**：采集时点的行号会随之后每一次代码改动漂移，而转引者（笔记/汇总/旧文档）不会跟着更新。转引链条越长，行号越不可信 —— 但结论往往仍然成立，于是错误被「正确的结论」掩护过去。
### Lesson
- **结论可以转引，证据必须回源**：任何行号 / commit / 数值，落进正式文档前一律回原始文件复核。
- `_scratch/**` 只能当**线索**，不能当**依据**（它的定位是一次性证据区，只增不删、不保证与代码同步）。
- 回源时若行号已漂移，就**用实测的新行号**，并在来源里写清是哪一次复核得到的。
### 以后
写文档时对每个 `file:line` 做一次「打开该文件、跳到该行、确认内容与结论相关」；做不到就改成不带行号的引用（只写文件名 + 函数名），**宁可少写行号，不可写错行号**。
（来源：本任务（T3）实测复核 —— 正确行号为 `Process.start` `:289`、`'--mode','rpc'` `:291`、stdout 逐行 `:321`、写 stdin `:583/:601/:617`、一次性 CLI `:767`；被推翻的转引见 `_scratch/archify-facts.md`；已升级为永久规则：[AGENTS.md](AGENTS.md) §5.3「转引的证据必须回源验证」）

---

## L23 归档/交付的完整性判据是逐字节哈希，不是「看着一样」

### 问题
把 `standards.txt` 归档进 `archive/` 时，用工具把内容写成了新文件。
### 结果
归档副本 **6024 B（LF）** vs 原件 **6358 B（CRLF）**：**正文 4053 字逐字符比对完全相同**，差异只有「**CRLF → LF（335 处）** + 末尾多 1 个换行」—— 但 **SHA-256 不符**。（已重拷修复，现两侧同为 `9CDEA46E…419D16`。）
### 原因
**经工具写入的文件会静默改行尾与末尾换行** —— 读写链路（编辑器、`Set-Content`、文本管道）会做行尾归一化与补换行，且**不报错、不提示**。因此「看着一样」在字节层面是假的。

### Lesson
- **归档/交付的完整性判据一律用哈希**（SHA-256 / 字节数），**不用目视、不用「正文相同」**。
- 判据要成对：**字节数 + 哈希**（只对哈希不解释差异，出问题难定位；只对字节数会漏掉等长改写）。
- 发现哈希不符时，先算「正文逐字符比对」把差异**定位到行尾/末尾换行**，再决定是否重拷。

### 以后
任何「复制/归档/交付」动作，收尾固定跑一次哈希比对并记进台账；
二进制或规范原文类资产**优先用逐字节拷贝**（`Copy-Item`），不要经过文本读写链路。
（来源：本任务（T3）归档 `standards.txt` 实测；判据细则见 [archive/README.md](archive/README.md) §3；
已升级为永久规则：[AGENTS.md](AGENTS.md) §5.3「归档/交付的完整性判据是逐字节哈希」）

---

## 候补 Lesson（素材已备，暂不展开）

- **L18 长按会被 `SelectableText` 的系统菜单消费**：正文的复制入口必须避开长按（改走右上角菜单）。
  （来源：根 `项目记忆.md:704-705`；commit `8e21c72`）
- **L19 本地回显必须与发出的 message 逐字一致**：否则回显去重失败、双份显示。
  （来源：根 `项目记忆.md:719-722`）
- **L20 别把静态文案当状态判据**：`engine_active 标记 存在 · 重开自动拉起` 在引擎已停止时也照写。
  （来源：`pipocket/issues/INDEX.md:210`）
- **L21 「目标机范围」这类结论会随项目推进作废**：根 `项目记忆.md:40-41` 曾写 OPPO PMA110
  「未装 pipocket、不是本项目目标机」，实际它已是**第二真机目标机**（phase-76/81/82/83/85/86 均以手机侧为主战场）。
  （来源：`_scratch/standards-reorg/VERIFY-STALE-ADDENDUM.md` A-22；`pipocket/docs/acceptance.md:4`）

## 规范依据（standards.txt）

本文件的模板与定位来自 `standards.txt` §1「LESSONS.md：真正的『踩坑记』」（原文 `:21-61`）：
小节名 `### 问题 / ### 结果 / ### 原因 / ### Lesson / ### 以后` **逐字取自该节示例**（原文 `:35-57`）。
该节明确本文件适合记录：「这次做任务学到了什么，以后遇到类似问题应该怎么做」（原文 `:23-25`），
并给出价值判断：「AI 下次做类似任务时，可以直接避免重复犯错」（原文 `:59-61`）。
文末职责表中本文件一行 = 「LESSONS.md ｜ 踩坑后得到的经验 ｜ 相关任务时」（原文 `:318`）。
最重要一条口径取自原文 `:328`：「LESSONS.md 是『我学到了什么』，AGENTS.md 是『以后绝对不能再犯什么』」。
本文件与 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)、[DECISIONS.md](DECISIONS.md) 的三者关系取自原文 `:150-164` 的关系树；
踩坑生命周期（可复现 → TROUBLESHOOTING → LESSONS → 会不会再发生？→ 是则升级 AGENTS.md）
取自原文 `:219-248` 与 §4（原文 `:169-210`）。
