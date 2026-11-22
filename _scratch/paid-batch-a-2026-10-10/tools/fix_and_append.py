import io

p = r'F:\workspace\pi-mobile\TODO.md'
s = io.open(p, encoding='utf-8').read()
bad = 'PA3VISIOONOK`→`PA3VISIONOK'
if bad in s:
    s = s.replace(bad, 'PA3VISIONOK')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('fixed typo')
else:
    print('typo pattern not found (check manually)')

# 证据 README §8 追加
p2 = r'F:\workspace\pi-mobile\_scratch\paid-batch-a-2026-10-10\README.md'
s2 = io.open(p2, encoding='utf-8').read()
add = '''

---

## 8. 第二批（同日）：ISSUE-093 修复（方案 A）+ 批次 B 真实失败态/中止（v1.2.16 / 205）

### 8.1 ISSUE-093 修复（用户拍板 A：附图时提示 + 一键切视觉模型）

**代码**：`attach.dart` 新增纯函数 `modelSupportsImages`（读 pi 目录 `input` 含 `image`；**缺字段保守判不支持**）/`findModel`/`visionModels`（同 provider 优先）；
`composePrompt(..., imagesSupported:)` 不支持时文案改为「（附件：图片 X——当前模型不支持图像输入，模型可能读不到这张图）」；
`chat_page._pickAndAttach` 对**图片**附件在体积/类型闸口后、入待发送列表前弹三选一（**切换到支持图像的模型** / 仍然添加 / 取消），切换走 `set_model` + 回读 `get_state`。
**测试**：`attach_test` +21 断言；新增 `vision_fallback_test`（20 条接线契约）⇒ 逻辑测试 **35/35**。

**真机验证（FACT，v1.2.16）**：

| 步 | 操作 | 结果 | 证据 |
|---|---|---|---|
| ① | 模型 = `deepseek · deepseek-v4-pro`（`input:["text"]`）+ 附图 | **弹窗出现**：标题「当前模型不支持图像输入」+ 正文（含「模型看不到图」+「`pa3pic.png` 已选好，切模型后会继续添加」）+ 三选项 | `shots/pb1_01_dialog.png` |
| ② | 点「取消」 | **不添加附件**（芯片为空） | `shots/pb1_02_cancelled.png` |
| ③ | 再附图 → 点「切换到 deepseek/deepseek-flash（支持图像）」 | **模型键变为 `deepseek · deepseek-flash`** 且 **附件芯片 `pa3pic.png · 5KB` 保留** | `shots/pb1_03_switched.png` |
| ④ | 发送纯 ASCII 提示词 | 回复**只存在于图内**的串 **`PA3VISIONOK`**（1 次真实视觉调用 ≈$0.001） | `shots/pb1_04_reply.png` |

### 8.2 批次 B：真实失败态与中止（≈$0.003）

| 场景 | 真机表现（FACT） | 判定 |
|---|---|---|
| **402 余额不足**（`moonshotai-cn · kimi-k3`） | 错误卡 **`⚠ 402 · 余额不足`** + 「对应供应商账户余额不足，请充值或更换供应商。」+ **「前往供应商设置 →」**；会话 `$0.00`（**未计费**） | ✅ 归因正确且**可执行** |
| **真中止**（长输出流式中点「停止」= composer 右端圆钮，`ui/chat.dart:981`） | 错误卡标题 **`⚠ 已中止`** ✓、明细 **`原始错误：Request was aborted`** ✓，但**正文是兜底 `请求失败。`** ✗ | ⚠️ **B4 判据未达成**（待拍板：正文改为「已按你的要求中止；本次回复不完整」+ 契约测试） |
| **引擎被停**（顺带样本） | 聊天页出现 **`引擎未运行 · 点击前往引擎页启动`**；已流出的正文保留显示（**无「已中断」标记**） | ✅ 提示可执行；中断标记未判定 |
| **HTTP 空闲超时** | **未跑** | ⚠️ 批次 B 残余 |

**设备还原（FACT）**：5 个探针会话**已删除**（残留 0：`B429PROBE` / 两篇 essay / 附件会话 / 空会话）、`/sdcard/pa3pic.png` 已删、自动旋转恢复、引擎保持运行。

**方法学（已回写 LESSONS L46）**：① **流式期间 `uiautomator dump` 可能失败**（本轮 `FileNotFoundError`）⇒ 只在流式窗口存在的控件（停止键）
要用**标定坐标**（`(2300,1940)`@3200×2136）+ dump 容错；② **「标题对了 ≠ 归因对」**：错误卡验收要看**标题/正文/动作**三件套，
只按「已中止」关键词判 PASS 会漏掉正文兜底这个真缺陷。
'''
io.open(p2, 'w', encoding='utf-8', newline='\n').write(s2.rstrip() + '\n' + add)
print('README §8 appended')
