# 21 pipoc（官方·暖色）第二轮 — **变体口径纠正 + 暗变体令牌自洽 ✓（亮变体待测）**

> 2026-10-09；真机 v1.1.73 / 185；抓图 21-pipoc/{r2fix,r2fixL}/。

## 关键发现（FACT）
1. **稿只有亮色变体**：UI-Design-Gemini/renders/ 里 pipoc 设计稿 = pipoc_tablet_{wide_4pane,wide_engine,portrait}.png（+ 手机稿），
   **没有 dark 变体稿**。稿值：canvas #FAF9F5 / pane #F0EEE6 / card #FFFFFF。
2. **本轮 pass_r2 21 选中了 picker 里的「21 暗色卡」** ⇒ 真机渲染 = _pipocDark 覆盖值：
   canvas #211F1C / pane #1A1917 / card #2A2825 —— 与 	okens.dart 的 _pipocDark **逐字节相同** ✓
   （**暗变体令牌接线正确**，这是一条真实结论）。
3. 因此本轮 4pane 比对表里的 Δ214–218 **不是缺陷**，而是「拿亮稿比暗实现」的口径错误
   （模型键 #D97757 在两变体共用 ⇒ Δ0 ✓ 反证了口径问题）。
4. cmd uimode night no **不改变**渲染 ⇒ 21 的亮/暗由 **picker 卡片**决定，不跟随系统实时切换。

## 工具缺陷（需修，影响 21/22 全部历史比对）
- pick.select(n) **不是变体感知的**：21 在 picker 里有两张卡（LIGHT / DARK），它会随滚动命中任意一张
  ⇒ 历史上「21 = 亮色」与今天「21 = 暗色」的差异由此而来。**修法**：pick.select 接受 variant 参数
  （21 默认 LIGHT、22 默认 DARK，与设计稿文件名一致），并在 verify 时校验 desc 含 LIGHT/DARK。

## 下轮动作
1. 修 pick.select 的变体选择（或直接点 desc 含 LIGHT 的 21 卡）→ 重抓 21-pipoc/r2fixL2/ → 用亮稿比对；
2. 22 pipog 同理（其设计稿若为暗色，则选 DARK 卡；并核 _pipogLight 覆盖）。


---

## 定案：**21 亮变体 = 全元素 Δ0（干净套）；暗变体 = _pipocDark 逐字节 ✓**

**亮变体（21-pipoc/r2fixL2/，nonwhite 0.358/0.351）**

| 元素 | 稿（pipoc_tablet_*） | 机 | Δ |
|---|---|---|---|
| rail 底 / 会话栏 pane | #F0EEE6 | #F0EEE6 | **0** |
| 页头底 / 输入 pill | #FAF9F5 | #FAF9F5 | **0** |
| 模型键底 | #D97757 | #D97757 | **0** |
| 引擎栏页头 | #FFFFFF | #FFFFFF | **0** |

**暗变体（21-pipoc/r2fix/）**：canvas #211F1C / pane #1A1917 / card #2A2825 = 	okens.dart 的 _pipocDark **逐字节相同** ✓
（稿无暗变体文件 ⇒ 只能做令牌自洽校验，**已通过**）。

**切换亮变体的可行路径（已验证）**：pick.select(21) 之后若仍是暗色，再 **点标定坐标 (900,458)**（picker 亮度分段的「浅色」档）
—— dump 里**不暴露**该分段节点（set_brightness 的 find 会落空，靠兜底坐标生效）⇒ 属于**工具改进点**：把 (900,458)/(1032,458) 标定值写进注释并在 verify 时校验 rail 色。
