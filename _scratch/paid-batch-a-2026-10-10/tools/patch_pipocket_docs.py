import io

ROOT = r'F:\workspace\pi-mobile'
HITS = []


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-16s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-16s %s' % (path, tag))
    HITS.append(tag)
    return True


ok = True

# ── pipocket：progress phase-133 ────────────────────────────────────
ok &= sub('pipocket/docs/progress.md',
          '## 规范依据（standards.txt）' if '## 规范依据（standards.txt）' in io.open(ROOT + r'\pipocket\docs\progress.md', encoding='utf-8').read() else None,
          '', 'noop') if False else True

p = ROOT + r'\pipocket\docs\progress.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## phase-133（2026-10-10）— 批次 A：真实付费 API 真机验证（A3 compact / 真实 E2E / 视觉附件；v1.2.15 / 204，**无代码改动**）

- **用户批准**：批次 A + 花费上限 **$0.10**。**实际花费 ≈$0.02**（App 会话卡口径：2× compact `$0.01` / 30.6k compact `<$0.01`，
  4 次小调用各 `<$0.01`）。全部探针会话与 `/sdcard` 夹具已清理。
- **① 真实对话 E2E（PASS）**：新建会话 → 模型 `deepseek · deepseek-flash` → `reply with exactly PA1OK` ⇒ 助手逐字 `PA1OK`；
  **ISSUE-090 统计条真实值** `1 轮 · 1 步 · 9 tok/s · 1.8k tok · 缓存命中 86.6%`。
- **② 真实工具调用 E2E（PASS）**：`Run this exact bash command…echo PA2TOOLOK` ⇒ 工具卡 `bash` + **`执行成功 · 0.0s ✓`（accent 实底）**
  + **入参条** `{ "command": "echo PA2TOOLOK", "timeout": 60 }` + 输出 `PA2TOOLOK`；统计条 `2 轮 · 3 步 · 5.5k tok · 缓存 89.3%`。
- **③ 视觉附件（先失败后成功）**：文本模型 `deepseek-v4-pro`（`input:["text"]`）下附图 ⇒ 模型回「I can't read the image」**（图未送达）**；
  切 `deepseek-flash`（`input:["text","image"]`）后同一附件 ⇒ 回复图内唯一串 **`PA3VISIONOK`** ⇒ 视觉贯通。⇒ **新立项 ISSUE-093**（附图不校验模型能力，需拍板）。
- **④ A3 compact（核心判据达成）**：**30.6k → `elapsedMs=4482`（4.48 s）**、**≈63k（2×）→ `elapsedMs=4702`（4.70 s）**，
  两者 `success:true`；请求→`compaction_start` 均 **~10 ms** ⇒ **未复现 stall**，延迟对上下文规模未表现超线性。
  同一诊断包内的历史帧（对照）：v4-pro 30.6k **7,206 ms 成功**；429 失败 807/1007/1039 ms；**`aborted:true` 7,078 ms**；空会话短路 **5 ms**。
  **INFERENCE**：v1.2.9 那次「≥11 分钟无回执」**不可复现**（同夹具 v1.2.10 亦 7.2 s）⇒ 归因不明；**UNKNOWN**：stall 原始触发条件仍未定位（缺当时诊断面证据）。
- **方法学（新回写 LESSONS L45）**：① `adb input text` **不支持 CJK**（含中文提示词静默发不出）；② MIUI 文件选择器按**文件名**找更稳；
  ③ **关面板不要按 BACK**（会退出 App，本轮踩中一次）。
- 无代码改动 ⇒ **无版本变更**（当前交付仍 v1.2.15 / 204）。证据 `_scratch/paid-batch-a-2026-10-10/README.md`。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('HIT   pipocket/docs/progress.md  phase-133')

# ── pipocket：acceptance §39 ────────────────────────────────────────
p2 = ROOT + r'\pipocket\docs\acceptance.md'
s2 = io.open(p2, encoding='utf-8').read()
add2 = '''

## 39. 批次 A：真实付费 API 真机验证（phase-133，2026-10-10，v1.2.15 / 204，无代码改动）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 真实对话 E2E | 真 provider（非 mock/导入）逐字回复 + 真实统计条数值 | ✅ `PA1OK`；`1 轮 · 1 步 · 9 tok/s · 1.8k tok · 86.6%` |
| 2 | 真实工具调用 E2E | 真实 bash 工具卡 + 入参条 + accent 徽标 + 输出哨兵 | ✅ `echo PA2TOOLOK` → `PA2TOOLOK`；`2 轮 · 3 步 · 5.5k tok · 89.3%` |
| 3 | 视觉输入贯通 | 回复**只存在于图内**的串 | ✅ `PA3VISIONOK`（vision 模型下）；文本模型下**未送达**（见 #4） |
| 4 | 附件能力校验 | 文本模型附图应有提示/阻断 | ⚠️ **未做**（现状静默降级）⇒ 立项 **ISSUE-093**（待拍板） |
| 5 | A3 端到端时间差 | 请求→首帧 / 请求→完成 + 是否 stall | ✅ 30.6k **10.6 ms / 4,482 ms**；≈63k **10.5 ms / 4,702 ms**；均 `success:true`，**未复现 stall** |
| 6 | 花费控制 | ≤ 用户批准上限 | ✅ 实际 ≈$0.02（上限 $0.10） |
| 7 | 设备还原 | 探针会话/夹具清理、诊断开关回默认 | ✅ |
| — | **残余（不计 PASS）** | stall 原始触发条件未定位（v1.2.9 观测不可复现）；跨供应商对照仅 429 失败样本；ISSUE-093 未修 | ⚠️ |
'''
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2.rstrip() + '\n' + add2)
print('HIT   pipocket/docs/acceptance.md  §39')

# ── pipocket：INDEX 追加 ISSUE-093 ──────────────────────────────────
p3 = ROOT + r'\pipocket\issues\INDEX.md'
s3 = io.open(p3, encoding='utf-8').read()
row = ('| ISSUE-093 | 当前模型**不支持图像输入**时 App 仍允许附图发送（静默降级，仅由模型口头兜底）'
       '（新建，2026-10-10，批次 A 真实 API 验证时实测） | 🟡 **已定性、未修（需拍板）**。**FACT**：模型 = `deepseek-v4-pro`'
       '（目录 `input:["text"]`）时，`+` 附图 → 芯片与气泡正常（单条，ISSUE-088 不回归）但**图片未进模型可见输入**，'
       '模型只能回「I can\'t read the image…」；切 `deepseek-flash`（`input:["text","image"]`）后同一附件回复图内唯一串 `PA3VISIONOK` ⇒ 视觉贯通。'
       '**缺口**：App 已知每个模型的 `input` 能力（`get_available_models`），却附图不校验、发送不提示，气泡还写「已作为视觉输入」。'
       '候选：A 附图时按能力提示 + 一键切到视觉模型（推荐）／B 发送前确认框／C 只改文案／D 只写文档。**阻塞 = 需拍板**；'
       '证据 `_scratch/paid-batch-a-2026-10-10/README.md` §3 + `shots/pa3b_02_reply.png`、`shots/pa4_01_reply.png` |\n')
io.open(p3, 'w', encoding='utf-8', newline='\n').write(s3.rstrip() + '\n' + row)
print('HIT   pipocket/issues/INDEX.md    ISSUE-093')

print('\n共 %d 处命中' % len(HITS))
