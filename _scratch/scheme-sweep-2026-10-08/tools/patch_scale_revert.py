# -*- coding: utf-8 -*-
"""回退「字体缩放补偿」改动：这些改动是为了迁就平板 1.25× 系统字号而做的，不是设计差异。

保留（与系统字号无关的真实差异）：
  * chipHeight 25 → 21（稿实测键高 21dp；Container 高度不受 textScaler 影响）
  * chips flex 3 → 4（给模型键留出稿所需的宽度）
  * modelMaxWidth 200 → 220
回退：
  * 页头标题 14.5 → 16.5（稿 ink 16.0dp ÷ 0.89 ≈ 18dp 字号，原值本就对）
  * chipFont 10.5 → 11.5
"""
import io

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\chat.dart'
s = io.open(P, encoding='utf-8').read()

subs = [
    ("              // 逐套比对（05 起）：稿页头会话名墨高实测 **16.0dp**（05/06/13/21 四套一致），\n"
     "              // 真机 16.5dp 字号得 18.4dp ⇒ 校准为 14.5dp（18.4 × 16.0/16.5 ≈ 14.3）。\n"
     "              size: metrics.compact ? 13.5 : 14.5,",
     "              // ⚠️ 口径（2026-10-08 复核）：本机系统 `font_scale = 1.25` 会把所有文字放大 25%，\n"
     "              // 与设计稿（按 1.0 出图）不可比；**比对基线统一为 font_scale 1.0**。\n"
     "              // 稿页头会话名 ink 16.0dp ⇒ 字号 ≈ 16.0/0.89 ≈ 18dp，原 16.5dp 正确（曾误改 14.5 已回退）。\n"
     "              size: metrics.compact ? 13.5 : 16.5,"),
    ("          // 逐套比对（2026-10-08 第三轮，05 起）：稿 `*_tablet_wide_4pane.png` 的模型键\n"
     "          // 实测高 **21dp**（原 25dp 偏大 19%）、键内文字 ≈10.5dp（原 11.5 会撑爆 200dp 键宽\n"
     "          // ⇒ 真机显示 `● deepseek · deeps…`）。\n"
     "          chipHeight: 21, chipFont: 10.5, topPadV: 10, inputMinH: 52,\n"
     "          inputFont: 14.5, msgMaxWidth: 700, compact: false,\n"
     "        );\n"
     "      case PiDensity.wide:\n"
     "        return const PiMetrics(\n"
     "          bodySize: 14.5, bodyHeight: 1.7, codeSize: 12, codeHeight: 1.75,\n"
     "          msgGap: 16, msgPadH: 24, msgPadV: 18, bubbleMax: .78,\n"
     "          chipHeight: 21, chipFont: 10.5, topPadV: 10, inputMinH: 52,",
     "          // 逐套比对（2026-10-08 第三轮，05 起）：稿 `*_tablet_wide_4pane.png` 的模型键\n"
     "          // 实测高 **21dp**（原 25dp 偏大 19%）；键内字号保持 11.5（稿 ink ≈11dp，1.0 基线下吻合）。\n"
     "          chipHeight: 21, chipFont: 11.5, topPadV: 10, inputMinH: 52,\n"
     "          inputFont: 14.5, msgMaxWidth: 700, compact: false,\n"
     "        );\n"
     "      case PiDensity.wide:\n"
     "        return const PiMetrics(\n"
     "          bodySize: 14.5, bodyHeight: 1.7, codeSize: 12, codeHeight: 1.75,\n"
     "          msgGap: 16, msgPadH: 24, msgPadV: 18, bubbleMax: .78,\n"
     "          chipHeight: 21, chipFont: 11.5, topPadV: 10, inputMinH: 52,"),
]
for a, b in subs:
    if a not in s:
        raise SystemExit('MISS: %r' % a[:90])
    s = s.replace(a, b, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('revert OK')
