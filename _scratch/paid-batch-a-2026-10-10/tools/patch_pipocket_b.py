import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-30s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-30s %s' % (path, tag))
    N[0] += 1
    return True


ok = True

# ── ISSUE-093 结项 ──────────────────────────────────────────────────
ok &= sub('pipocket/issues/ISSUE-093.md',
          '> 状态：🟡 **已定性（FACT）；未修** —— 修法涉及交互取舍，**需拍板**。',
          '> 状态：✅ **已修复 + 真机验证（2026-10-10，v1.2.16 / 205；用户拍板方案 A）** —— 附图时按模型 `input` 能力提示 + 一键切视觉模型。',
          'ISSUE-093 状态')

ok &= sub('pipocket/issues/ISSUE-093.md', '## 1【做什么】',
          '''## 0【结论（2026-10-10 修复，方案 A）】

| 项 | 处置 | 落点 |
|---|---|---|
| 能力判据 | 纯函数 `modelSupportsImages`（读目录 `input` 含 `image`；**缺字段 ⇒ 保守判不支持**）、`findModel`、`visionModels`（同 provider 优先） | `attach.dart` |
| 附图闸口 | **图片**附件在体积/类型校验后、入待发送列表前弹 `piSheet` 三选一：**切换到 <provider/id>（支持图像）** / 仍然添加 / 取消；切换走 `set_model` + 回读 `get_state` | `chat_page.dart` `_pickAndAttach` / `_guardImageCapability` |
| 文案如实 | `composePrompt(..., imagesSupported: …)`：不支持时写「（附件：图片 X——当前模型不支持图像输入，模型可能读不到这张图）」 | `attach.dart` / `chat_page.dart` |
| 测试 | `attach_test` +21 断言；新增 `vision_fallback_test` 20 条接线契约（逻辑测试 **35/35**） | `app/test/logic/` |

**真机验证（FACT，v1.2.16）**：① v4-pro + 附图 ⇒ 弹窗（标题「当前模型不支持图像输入」+ 正文 + 三选项）`shots/pb1_01_dialog.png`；
② 取消 ⇒ 不添加；③ 点「切换到 deepseek/deepseek-flash」⇒ 模型键已切且附件保留；④ 发送 ⇒ 回复**图内唯一串 `PA3VISIONOK`**（≈$0.001）。
**残余**：目录取不到（离线/无凭证）时按「支持图像」处理 ⇒ 不提示（未构造该场景）。

---

## 1【做什么】''', 'ISSUE-093 结论')

# ── INDEX：ISSUE-093 行状态 ─────────────────────────────────────────
ok &= sub('pipocket/issues/INDEX.md',
          '| ISSUE-093 | 当前模型**不支持图像输入**时 App 仍允许附图发送（静默降级，仅由模型口头兜底）',
          '| ISSUE-093 | ✅ **已修复 + 真机验证（2026-10-10，v1.2.16/205，用户拍板方案 A）** —— 附图时按模型 `input` 能力提示 + 一键切视觉模型；`attach.dart` 新增纯函数 `modelSupportsImages`/`findModel`/`visionModels`，`composePrompt` 文案如实；`chat_page._guardImageCapability` 三选一（切换/仍然添加/取消）。真机：弹窗 ✓、取消不添加 ✓、一键切换后模型键变 `deepseek-flash` 且附件保留 ✓、发送后回复图内唯一串 `PA3VISIONOK` ✓。逻辑测试 35/35。残余：目录取不到时不提示（未构造）。 原始条目：当前模型**不支持图像输入**时 App 仍允许附图发送（静默降级，仅由模型口头兜底）',
          'INDEX ISSUE-093')

# ── progress phase-134 ─────────────────────────────────────────────
p = ROOT + r'\pipocket\docs\progress.md'
s = io.open(p, encoding='utf-8').read()
add = '''

---

## phase-134（2026-10-10）— ISSUE-093 修复（文本模型附图提示 + 一键切视觉模型，v1.2.16 / 205）+ 批次 B 真实失败态/中止取证

- **用户拍板**：ISSUE-093 选 **方案 A**；批次 B（真实失败态与中止映射，≤$0.02）。
- **ISSUE-093 修复（代码）**：`attach.dart` 新增纯函数 `modelSupportsImages`（**缺 `input` 字段 ⇒ 保守判不支持**）/`findModel`/`visionModels`（同 provider 优先）；
  `composePrompt(..., imagesSupported:)` 文案如实（不再无条件说「已作为视觉输入」）；`chat_page._pickAndAttach` 在**图片**附件通过体积/类型闸口后调
  `_guardImageCapability`，弹三选一（**切换到支持图像的模型** / 仍然添加 / 取消），切换走 `set_model` + 回读 `get_state`。
  **真机（FACT）**：v4-pro + 附图 ⇒ 弹窗 ✓；取消 ⇒ 不添加 ✓；一键切换 ⇒ 模型键变 `deepseek-flash` 且附件保留 ✓；
  发送 ⇒ 回复图内唯一串 **`PA3VISIONOK`** ✓（1 次真实视觉调用 ≈$0.001）。
- **闸门**：`dart analyze` 0 / 逻辑测试 **35/35**（`attach_test` +21 断言、新增 `vision_fallback_test` 20 条约）/ 单包构建 `√ Built 68.9MB` / 产物双读 + zip + 镜像一致 / 装机 **1.2.16**。
- **批次 B（真实付费，≈$0.003）**：① **402 余额不足**（`moonshotai-cn · kimi-k3`）⇒ 错误卡 `⚠ 402 · 余额不足` + 可执行动作 ✓（未计费）；
  ② **真中止**（长输出流式中点停止键）⇒ 标题 `⚠ 已中止` ✓ 但**正文落兜底 `请求失败。`**，明细 `原始错误：Request was aborted`
  ⇒ **B4 判据「正文不落兜底」真机未达成**（新证据，待拍板改文案）；③ 引擎被停 ⇒ 聊天页 `引擎未运行 · 点击前往引擎页启动` ✓（正文无中断标记）；
  ④ `httpIdleTimeoutMs` 超时样本**未跑**（残余）。
- **设备还原（FACT）**：5 个探针会话删除（残留 0）、`/sdcard/pa3pic.png` 删除、自动旋转恢复、引擎保持运行。
- 证据：`_scratch/paid-batch-a-2026-10-10/README.md` §8；交付记录 `releases/VERSIONS-v1.2.16.md`。
'''
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + '\n' + add)
print('HIT   pipocket/docs/progress.md     phase-134')
N[0] += 1

# ── acceptance §40 ─────────────────────────────────────────────────
p2 = ROOT + r'\pipocket\docs\acceptance.md'
s2 = io.open(p2, encoding='utf-8').read()
add2 = '''

## 40. ISSUE-093 修复 + 批次 B 真实失败态/中止（phase-134，2026-10-10，v1.2.16 / 205）

| # | 验收项 | 判据 | 结果 |
|---|--------|------|------|
| 1 | 文本模型附图应提示 | 弹窗含「当前模型不支持图像输入」+ 一键切换项 | ✅ `shots/pb1_01_dialog.png` |
| 2 | 取消不添加 | 取消后待发送附件为空 | ✅ |
| 3 | 一键切换生效且不丢附件 | 模型键变为支持图像者 + 附件芯片仍在 | ✅ `deepseek-flash` + `pa3pic.png · 5KB` |
| 4 | 切换后真能读图（不回归） | 回复**只存在于图内**的串 | ✅ `PA3VISIONOK`（1 次真实调用 ≈$0.001） |
| 5 | 文案如实 | 不支持分支不再写「已作为视觉输入」 | ✅ 纯函数断言 + 契约测试 |
| 6 | 真实 provider 失败归因 | 错误卡给可执行动作、非兜底 | ✅ `⚠ 402 · 余额不足` + 「前往供应商设置 →」（未计费） |
| 7 | 真实中止 | 标题/正文可读且不落兜底 | ⚠️ 标题 `⚠ 已中止` ✓ / **正文仍 `请求失败。`** ⇒ **未达成**（登记待拍板） |
| 8 | 闸门 | analyze 0 + 测试全绿 + 单包构建 + 装机 | ✅ 35/35；`E177810C…B613` |
| — | **未验证（不计 PASS）** | `httpIdleTimeoutMs` 超时样本；中止后正文的「已中断」标记；目录取不到时的提示策略 | ⚠️ |
'''
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2.rstrip() + '\n' + add2)
print('HIT   pipocket/docs/acceptance.md   §40')
N[0] += 1

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
