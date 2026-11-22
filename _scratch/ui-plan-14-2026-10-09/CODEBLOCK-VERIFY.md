# 收口①：markdown 代码块的真机验证（第 6 轮，2026-10-09）

## 结论：**发送链路已打通；被供应商 429 限流阻断**

| 环节 | 结果 | 证据 |
|---|---|---|
| 切 ASCII 输入法 | ✅ db shell ime set com.snapchat.android/com.snap.keyboard.lib.SnapKeyboardIME（原 FlyIME 中文组字态会把字卡在候选栏） | make_codeblock5.py 输出 IME = ...SnapKeyboardIME |
| composer 聚焦 | ✅ 弹键盘后 composer 上移至 (1060,941)-(2270,1051)，pi.dump 取 ocused="true" 的 EditText 即它 | 同上 |
| 输入 ASCII 提示词 | ✅ input text（空格转 %s） | 输入后 dump 到框内 text |
| **发送** | ✅ 点 composer 右端**发送箭头** (2330,996)（不是 Enter！）⇒ 用户气泡出现 | cb7_05.png / cb8_06.png 用户气泡 |
| 模型回复 | ❌ **⚠ 429 · 供应商限流（两次）** | cb7_05.png、cb8_06.png 错误卡 |

## 判据（下次照做）

1. 先切 ASCII IME（否则中文 IME 组字态 ⇒ Enter/点箭头都发不出）；
2. 点 composer → dump 找**聚焦**的 EditText；
3. input text ASCII 提示词（如 please show a 5-line dart code example in a fenced code block）；
4. 点 (2330, 996)（弹键盘布局下的发送箭头）；
5. 等 20–60s → 截图 → 取代码块区域语法色 vs codeBg 做对比度复核。
6. **前提**：供应商不限流（本轮两次均 429；opencode go · deepseek v4.1 flash）。

## 顺带确认（FACT）

- 应用 **markdown 渲染正常**：cb4_05.png 里真实会话回复的标题/加粗/列表都按 markdown 渲染；
  因此「代码块渲染路径可用」缺的只是**一条含 ` 的成功回复**。
- 数值证据仍在：5 套浅色 codeBg 主题的语法色对比度 **1.83–2.41 → 3.56–4.69**（contrast_audit.py）。
