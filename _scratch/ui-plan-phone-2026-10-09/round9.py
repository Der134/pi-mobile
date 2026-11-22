# -*- coding: utf-8 -*-
"""Goal 第 2 轮收尾：CHANGELOG 精确 HEAD/产物 + TODO「UI 冻结判据 & 新功能落地前置」。"""

P = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = open(P, encoding='utf-8').read()
s = s.replace('- **代码 HEAD = v1.1.75（手机线首轮）**；上一里程碑 = `83b8f3b`',
              '- **代码 HEAD = `8b06297`**（2026-10-09：v1.1.75 手机线首轮 P-1）；上一里程碑 = `83b8f3b`', 1)
s = s.replace('**当前交付产物 = v1.1.74 / 186**（pipoc `57B5207B…C605` / pipog `197D814F…D182`，',
              '**当前交付产物 = v1.1.75 / 187**（pipoc `6B2FEAD2…4EC37` / pipog `093D6010…2F604`，', 1)
open(P, 'w', encoding='utf-8', newline='\n').write(s)

Q = r'F:\workspace\pi-mobile\TODO.md'
t = open(Q, encoding='utf-8').read()
SEC = """
## UI 冻结判据 & 新功能落地前置（2026-10-09 给出）

### A. UI 冻结判据（全部满足 ⇒ 判定「UI 可交付」）

1. **设计稿可见元素全部有据**：平板 05–22（台账 §1–§22，含 21/22 双变体）与手机 5 视图均已比对；
   「稿有/机无」「机有/稿无」一律单列为 **chrome 差异**，不计缺陷。
2. **可比范围内无未解释差异**：令牌色 Δ≤10；元素尺寸差异有明确归因，或已显式登记待拍板。
3. **闸门全绿**：`dart analyze` 0；逻辑测试 27/27；双 flavor 前台构建并覆盖 `releases/`；
   **平板 + 手机双端装机同版本**；真机截图验页（非白比 > 0，防整页空白）。
4. **文档单一权威源同步**：CHANGELOG（版本总表 / 代码基线 / 时间线）、TODO 开放项、台账、
   `pipocket/releases/VERSIONS-vX.md`、MEMORY / LESSONS（含过期判据清查）。

### B. 当前状态（2026-10-09，v1.1.75 / 187）

- 判据 1 ✅（平板 05–22 + 手机 5 视图）；2 ✅（唯一残余 = P-1 残余 10 dp、P-3 页头密度，均已登记）；
- 3 ✅（analyze 0 / 27-27 / 双 flavor / 双端 1.1.75 / 平板非白 0.9800）；4 ✅。

### C. 待用户拍板（决定 UI 是否真正冻结）

| 项 | 现状 | 选项 |
|---|---|---|
| **P-1** 手机 composer pill 高 | 稿 37 dp / 机 47 dp（已由 52 收敛） | (a) 接受（保 44 dp 触控目标） ｜ (b) 强制 37 dp（缩按钮或裁切） |
| **P-3** 手机页头密度 | 两行中心距 38.5 dp vs 稿 19 dp；总占位 74 vs 37 dp | (a) 接受 ｜ (b) 按稿收紧手机页头内边距 |

### D. 新功能落地前置（可执行）

1. 上述两项拍板后即可**冻结 UI**：此后主题/签名层只做「不改令牌语义」的增量；
2. TODO §1 开放项按 P0→P3 执行：**A1**（默认模型 410 —— 根因已随 ISSUE-079 换代消除，待真机复验）、
   **A3**（compact stall，维持「不可判定」）、**A4**（内置 npm 降级修正随下一版交付）；
3. **入参条**验证需可用 MCP 端点（当前无）；**pipog 装机复验**可与任一功能版同批做；
4. 每版必跑：`dart analyze` + 27 逻辑测试 + 双 flavor 构建 + 双端装机 + 截图验页 + 文档同步。
"""
if 'UI 冻结判据 & 新功能落地前置' not in t:
    t = t.rstrip() + '\n' + SEC
    open(Q, 'w', encoding='utf-8', newline='\n').write(t)
print('ok: changelog=', '代码 HEAD = `8b06297`' in open(P, encoding='utf-8').read(),
      'todo=', 'UI 冻结判据' in open(Q, encoding='utf-8').read())
