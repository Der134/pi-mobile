# 一次性脚本：把 L22 与对应 Runbook 追加进 LESSONS.md / TROUBLESHOOTING.md（v1.1.15 收尾用）
import os

R = r'F:\workspace\pi-mobile'

lesson = """## L22 release 版整页空白 = build 期异常（`CrossAxisAlignment.stretch` 撞无界高度）

### 问题
引擎页在 v1.1.14 release 包上**整页空白**（左侧 rail 正常、内容区全白），按「数据没加载」方向排查无果；
同日把主题签名条 `PiSignatureStrip` 从「引擎栏」搬到「引擎页顶部」后首次出现。

### 结果
`dart analyze` 0 问题、逻辑测试全绿、构建成功——**静态闸门全通过，但页面在真机上是空白**；
定位靠「改前能渲染 / 改后空白」的二分 + 读新增代码里的 `Row(crossAxisAlignment: CrossAxisAlignment.stretch)`。

### 原因
- 该组件挂在 `ListView` 里 ⇒ **高度约束无界**；`CrossAxisAlignment.stretch` 要求交叉轴（此处为高度）有界，
  抛 unbounded height / infinite height 异常；
- **release 模式下 build 异常不画红屏**，只留空白（debug 才会看到红色错误框）⇒ 视觉现象极难反推。

### Lesson
- **release 空白 = 先怀疑 build 期异常**，再考虑数据未加载；
- 组件只要可能进 `ListView` / `SingleChildScrollView`，**不要用 `CrossAxisAlignment.stretch`**
  （改用 `IntrinsicHeight`、固定高度或让子项自适应）；
- 静态闸门（analyze / 逻辑测试）**证明不了渲染**：改布局后必须真机截图。

### 以后
1. 滚动容器内的 Row/Column 一律不用 `CrossAxisAlignment.stretch`；
2. 布局改动 → 真机截图复核；
3. 见到「release 空白但 rail 正常」直接走 TROUBLESHOOTING 同名 Runbook。

（来源：2026-10-08 v1.1.14→v1.1.15 修复；证据 `_scratch/design-gap-2026-10-08/09_engine_page.png`（空白）
→ `10_crop.png`（修复后正常））

"""

p = os.path.join(R, 'LESSONS.md')
s = open(p, encoding='utf-8').read()
marker = '## 候补 Lesson（素材已备，暂不展开）'
assert marker in s, 'LESSONS marker not found'
s = s.replace(marker, lesson + marker, 1)
open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('LESSONS ok')

runbook = """## release 版整页空白（内容区全白，rail 正常）

### Symptoms
真机 release 包打开某页只见背景/侧栏，**内容区全白**；同页在 debug 下会显示红色错误框。

### Diagnosis
1. `adb logcat -d | grep -i flutter` 在 release 下**通常抓不到**（日志被过滤）⇒ 别把「没日志」当「没异常」；
2. 用「上一个能渲染的版本 / 本次改动」做二分（本例：签名条从引擎栏搬到引擎页顶部后首次出现）；
3. 检查新增或移动的布局里有没有 `CrossAxisAlignment.stretch`、`Expanded` 用在无界高度、`Spacer` 在无界 Column 中等。

### Root Cause
组件挂在 `ListView` / `SingleChildScrollView`（高度无界）里却用了 `CrossAxisAlignment.stretch`
（要求交叉轴有界）⇒ build 期抛 unbounded/infinite height 异常；**release 不画红屏，只留空白**。

### Fix
去掉 `CrossAxisAlignment.stretch`（或包 `IntrinsicHeight`，或给明确高度）。见 `LESSONS.md` L22。

### Verification
真机重装后截图确认内容渲染（本例 `_scratch/design-gap-2026-10-08/10_crop.png`：
引擎页首屏签名 KPI 条 + 「引擎运行中」卡 + 4 个 KPI 卡全部可见）。

"""

p2 = os.path.join(R, 'TROUBLESHOOTING.md')
s2 = open(p2, encoding='utf-8').read()
m2 = '## 规范依据（standards.txt）'
assert m2 in s2, 'TROUBLESHOOTING marker not found'
s2 = s2.replace(m2, runbook + '---\n\n' + m2, 1)
open(p2, 'w', encoding='utf-8', newline='\n').write(s2)
print('TROUBLESHOOTING ok')
