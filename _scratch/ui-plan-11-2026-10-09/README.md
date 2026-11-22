# 11 feature（功能矩阵）第二轮比对 — 证据包（F-30）

> 用户指令（2026-10-09）：「下一个」。
> 交付版本：**v1.1.69 / 181**（双 flavor）；交付记录 `pipocket/releases/VERSIONS-v1.1.69.md`；
> 台账 `_scratch/scheme-sweep-2026-10-08/DIFF-LEDGER.md` §11 第二轮。
> 本目录只增不删；PNG 不入库，`.py` 与 `README.md` 入库。

## 1. 结论

| # | 缺陷 | 根因（回源） | 处置（真机复验，**FACT**） |
|---|---|---|---|
| **F-30** | 遥测条三格**同色**（真机 `#FEF1CF`），稿里**中格高亮** | 11 skin 用单色 `cellBg: t.accent.withValues(alpha: .12)`；稿的**引擎稿 + 竖屏稿**逐格采样都是「中格 `#FDE68A`（amber-200）/ 左右 `#FEF3C7`（amber-100）」⇒ 设计高亮，非噪声 | `blockColors: [Color(0xFFFEF3C7), Color(0xFFFDE68A), Color(0xFFFEF3C7)]`（复用既有逐格上色能力，**无新字段**）⇒ 真机 **Δ0/0/0**（改前 Δ8/69/8）✅ |

## 2. 方法

- **归一化**（引擎/竖屏稿不含 rail，台账 S1）：真机内容列 1156dp → 1280，系数 **1.108 px/设计dp**；
  未归一化的 `p3cmp` engine 探针只作线索（本轮它把「中格 Δ69」报对了，但另有两项是错位）。
- **双视口交叉验证**：一个「设计高亮」类结论必须在**两个视口**都成立（本轮引擎稿 + 竖屏稿一致），
  避免把单张稿的渲染噪声当设计意图（对照 LESSONS L28）。

## 3. 复现

```powershell
python tools/pass_r2.py 11 r2            # 切主题（语义反查）+ 三视口
python tools/recap_top.py 11 r2fix2      # 回顶版
python tools/review_r2.py 11 r2fix       # R1–R4 复核包
python tools/norm_pair.py 11 engine r2fix
python probe11.py                        # 本目录：4pane 平坦区 + 引擎页归一化逐格 + 交付对图
```

## 4. 遗留（见交付记录 §5）

① 聊天栏 pane 底（稿 `#FFFFFF` vs 机 `#FAF8F5`，Δ10）——与 10 的 Δ7 同源的**跨主题共享映射**；
② 浅色 `codeBg` 主题的 **markdown 语法预设**（04/08/11/13 = `vsDark`）⇒ **UNKNOWN**，需带代码块的会话复现；
③ 分组表头（已拍板保留）；④ 工具卡「入参」条（已实现，无 MCP 端点 ⇒ 未验证）。
