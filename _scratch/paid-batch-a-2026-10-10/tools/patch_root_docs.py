import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True

# ── CHANGELOG：时间线新增五十三期（无版本变更） ─────────────────────
entry = '''### 2026-10-10（五十三期）— **批次 A：真实付费 API 真机验证**（A3 compact 收尾 / 真实 E2E / 视觉附件；**无版本变更**，当前交付仍 v1.2.15 / 204）

**用户指令**：「引擎进程可用付费API测试，平板端还差什么工作」⇒ 我给出缺口清单后，用户批准 **批次 A**、**花费上限 $0.10**。

1. **花费（FACT，App 会话卡口径）**：**≈$0.02**（2× 上下文 compact `$0.01`；30.6k compact `<$0.01`；4 次小调用各 `<$0.01`）⇒ 未超上限。
   探针会话与 `/sdcard` 夹具**已清理**，compact 诊断帧开关**已还原 OFF**（逐项复读 `checked`）。
2. **① 真实对话 E2E（PASS）**：新建会话 → 模型 `deepseek · deepseek-flash` → `reply with exactly PA1OK` ⇒ **助手逐字 `PA1OK`**；
   **ISSUE-090 统计条真实值** `1 轮 · 1 步 · 9 tok/s · 1.8k tok · 缓存命中 86.6%`。
3. **② 真实工具调用 E2E（PASS）**：`bash` 工具卡 + **`执行成功 · 0.0s ✓`（v1.2.14 修复后的 accent 实底）** + **入参条**
   `{ "command": "echo PA2TOOLOK", "timeout": 60 }` + 输出 `PA2TOOLOK`；统计条 `2 轮 · 3 步 · 55…` ⇒ `5.5k tok · 缓存 89.3%`。
4. **③ 视觉附件（先失败后成功，失败样本本身是新发现）**：文本模型 `deepseek-v4-pro`（`input:["text"]`）下附图 ⇒
   模型回「**I can't read the image…**」**图未送达**；切 `deepseek-flash`（`input:["text","image"]`）后同一附件 ⇒
   回复**只存在于图内**的串 **`PA3VISIONOK`** ⇒ 视觉贯通。⇒ **新立项 [ISSUE-093](pipocket/issues/ISSUE-093.md)**
   （附图不校验模型能力、气泡谎称「已作为视觉输入」，需拍板 A/B/C/D）。
5. **④ A3 compact（核心判据达成，FACT）**：**30.6k → `elapsedMs=4482`（4.48 s）**、**≈63k（2× 夹具）→ `elapsedMs=4702`（4.70 s）**，
   两者 `success:true`（产出 summary）；请求→`compaction_start` 均 **~10 ms** ⇒ **未复现 stall**，延迟对上下文规模**未表现超线性**。
   同一诊断包内的历史帧（对照，本机本月早轮）：`deepseek-v4-pro` 30.6k **7,206 ms 成功**；429 失败 **807 / 1,007 / 1,039 ms**；
   **`aborted:true` + `elapsedMs=7078`**（客户端中止留痕）；空会话短路 **5 ms（"Nothing to compact"）**。
   **INFERENCE**：v1.2.9 那次「≥11 分钟无回执」**不可复现**（同一夹具在 v1.2.10 用 v4-pro 也是 7.2 s）⇒ 该次异常归因不明；
   **UNKNOWN（残余）**：stall 的原始触发条件仍未定位（缺当时无诊断面的证据）；跨供应商对照目前只有 429 失败样本。
6. **方法学（本轮新增，已回写 [LESSONS.md](LESSONS.md) L45）**：① `adb shell input text` **不支持 CJK**（含中文的提示词会静默发不出，
   本轮因此误判一次「工具轮失败」）；② MIUI 文件选择器按**文件名**在列表里找（可滚动）比用「搜索」稳；
   ③ **关面板不要按 BACK** —— 会**退出 App**（本轮踩中，后续读数全落桌面），面板用点外部/再点触发键关闭。
7. **无代码改动 ⇒ 无版本变更**：当前交付仍 **v1.2.15 / 204**，代码 HEAD `2d1dc6a`（紧随的 `0ba2903` 仅文档）。
   证据包 `_scratch/paid-batch-a-2026-10-10/README.md`（含诊断包原文 `diag_a3_*.txt`）。

'''
ok &= sub('CHANGELOG.md', '### 2026-10-10（五十二期）', entry + '### 2026-10-10（五十二期）', 'CHANGELOG 五十三期')

# ── TODO：A3 收尾 + 新增 B20/B21 ───────────────────────────────────
ok &= sub('TODO.md', '### A3 compact 大会话 stall 【✅ 已收尾（2026-10-10，v1.2.10/199）：拿到逐帧时间差；本轮未复现】',
          '### A3 compact 大会话 stall 【✅ 已收尾（2026-10-10；v1.2.10/199 拿到逐帧时间差 + v1.2.15/204 批次 A 真实付费复测：未复现）】',
          'TODO A3 标题')

ok &= sub('TODO.md', '### A4 内置 npm 降级修正',
          '**2026-10-10 批次 A（真实付费 API，用户批准，花费 ≈$0.02）追加（FACT）**：\n'
          '- **30.6k tokens 会话：请求→`compaction_start` 10.6 ms；请求→`compaction_end`/`response` `elapsedMs=4482`（4.48 s），`success:true`**；\n'
          '- **≈63k tokens（2× 夹具，245 KB / 101 条）：10.5 ms / `elapsedMs=4702`（4.70 s），`success:true`** ⇒ **延迟未随上下文超线性**（+5%）；\n'
          '- 同一诊断包历史帧对照：`deepseek-v4-pro` 30.6k **7,206 ms 成功**；429 失败 807/1,007/1,039 ms；**`aborted:true` 7,078 ms**；空会话短路 5 ms；\n'
          '- **⇒ 未复现 stall**；v1.2.9 的「≥11 分钟无回执」**不可复现**（同夹具 v1.2.10 亦 7.2 s）⇒ 归因不明。\n'
          '- **仍开放（UNKNOWN）**：stall 原始触发条件未定位（缺当时诊断面证据）；跨供应商对照仅有 429 失败样本；**App 侧压缩期间无停止按钮**（历史「用户点停止」路径仍不可达）。\n'
          '- 证据 `_scratch/paid-batch-a-2026-10-10/README.md` §4（含 `diag_a3_*.txt` 原文）。\n\n'
          '### A4 内置 npm 降级修正',
          'TODO A3 批次A 追加')

ok &= sub('TODO.md', '- **B19（新，2026-10-10）22 亮变体无设计稿**',
          '- **B20（新，2026-10-10，**待拍板**）文本模型附图静默降级（ISSUE-093）**：做什么=附图时按模型 `input` 能力提示/一键切视觉模型（候选 A/B/C/D）；\n'
          '  验收=文本模型下用户发送前知道「读不到图」且有不回归证据（视觉模型下仍一次成功、气泡仍单条）；阻塞=**等拍板**。\n'
          '- **B21（新，2026-10-10）真实 provider 的**失败态与中止映射**未在 v1.2.15 复测**：做什么=真实 429/超时/中止 → hero 卡归因与 `aborted` 映射（B2/B3/B4/C5 同族）；\n'
          '  验收=各有真机样本；阻塞=未做（批次 A 未含；用户只批了 A）。\n'
          '- **B19（新，2026-10-10）22 亮变体无设计稿**',
          'TODO B20/B21')

# ── LESSONS：L45 ───────────────────────────────────────────────────
l45 = '''

## L45 真实调用轮的四条硬坑：CJK 输入 / 文件选择器 / BACK / 证据出口（2026-10-10，v1.2.15 批次 A）

- **FACT**：
  ① **`adb shell input text` 不支持 CJK** —— 含中文的提示词**静默发不出**（本轮第二条提示词写「…然后只回复该输出」，
     结果统计条「轮/步」不变，我一度误判为「工具轮失败」，其实是**输入根本没进去**）；
  ② **MIUI 文件选择器**（`com.android.fileexplorer.picker.PickMainNavigatorActivity`）：`搜索` 分支不可靠，
     **在「最近/图片」列表里按文件名找**（可滚动）→ 点选 → 右侧 `确定` 才是稳路径；
  ③ **关面板/抽屉不要按 BACK** —— `keyevent 4` 会**退出 App**（本轮踩中：关统计面板后所有读数落到桌面，白跑一轮）；
  ④ **帧级证据的唯一可靠出口 = 诊断包**：`导出诊断包` → `adb pull /sdcard/Android/data/<pkg>/files/diagnostics/`
     → grep `[diag`；包内**同时含历史帧**（本轮据此拿到 v4-pro 7.2 s、429、abort 三类对照，**零额外花费**）。
- **Rule**：
  ① 自动化提示词**只用 ASCII**；必须中文时改用 ADBKeyboard 之类输入法或走 `am` 广播；
  ② UI 自动化**禁用 BACK**（AGENTS §5.3 ① 已有规则，本轮再次违反 ⇒ 引用时按「已验证」处理）；
  ③ 任何「操作后读数没变」的结论，先排查**输入是否真的进去**（对比操作前后的统计条/字段回读），再判功能；
  ④ 需要「端到端时间差/帧序列」时，**优先设计成诊断包可取证**，并把历史帧一起当对照（省一轮真实调用）。
'''
p = ROOT + r'\LESSONS.md'
s = io.open(p, encoding='utf-8').read()
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + l45)
print('HIT   LESSONS.md     L45')
N[0] += 1

print('\n共 %d 处命中' % N[0])
