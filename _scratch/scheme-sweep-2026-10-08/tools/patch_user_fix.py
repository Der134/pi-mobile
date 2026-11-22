# -*- coding: utf-8 -*-
"""用户 2026-10-08 三报修 + 模型键截断兜底。

  1) 05 巨型 RPC 值「压扁」：`piTitle` 把 spec.titleLetterSpacing(-2.5，为 72–96pt 巨排设计)
     套到 26dp 字号 ⇒ 字挤成一团（`132ms` 已看不清）。改**按字号等比**的字距。
  2) 07 签名格文字左对齐 → 稿是**居中**：`_skin('dimensional').center = true`。
  3) 页头第 2 行三项指标未紧贴右框：稿左右内边距实测 ≈16 / 10dp，实现用 msgPadH=24
     ⇒ 页头单独用 14dp（指标右端距右框 22dp → ≈12dp，与稿 10dp 对齐）。
  4) 模型键在长 provider（`opencode-go · deepseek-v4-pro`）下仍省略 ⇒ PiChip 文本改
     `FittedBox(scaleDown)`：放不下时**缩字号**而不是丢字（「逐个文字」优先）。
"""
import io

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_signature.dart'
s = io.open(P, encoding='utf-8').read()

subs = [
    # ---- 1) 05 巨型值：字距按字号等比 ----
    ("        Text(tel[0].$2,\n"
     "            style: piTitle(t,\n"
     "                size: narrow ? 16 : 26,\n"
     "                weight: FontWeight.w800,\n"
     "                color: t.text,\n"
     "                applyScale: false)),",
     "        // 字距必须**按字号等比**：`spec.titleLetterSpacing` 是给 72–96pt 巨排定的（05 = -2.5），\n"
     "        // 直接套到 26dp 会把字形挤成一团（用户 2026-10-08 实测：`132ms` 已看不清）。\n"
     "        Text(tel[0].$2,\n"
     "            maxLines: 1,\n"
     "            softWrap: false,\n"
     "            style: piTitle(t,\n"
     "                    size: narrow ? 16 : 26,\n"
     "                    weight: FontWeight.w800,\n"
     "                    color: t.text,\n"
     "                    applyScale: false)\n"
     "                .copyWith(\n"
     "                    letterSpacing:\n"
     "                        (t.spec.titleLetterSpacing ?? 0) * ((narrow ? 16 : 26) / 72))),"),
    # ---- 2) 07 签名格居中 ----
    ("      case 'dimensional':\n"
     "        return _TelSkin(\n"
     "          blocks: true,\n"
     "          blockColors: [t.bgRaised, t.bgRaised, t.bgRaised],\n"
     "          labelColors: [t.accent, t.ok, t.warn],\n"
     "          cellRadius: t.cardRadius,\n"
     "          cellBorderW: 0,\n"
     "          cellShadow: t.shadow,\n"
     "          icons: true,\n"
     "          gap: 8,\n"
     "        );",
     "      case 'dimensional':\n"
     "        return _TelSkin(\n"
     "          blocks: true,\n"
     "          blockColors: [t.bgRaised, t.bgRaised, t.bgRaised],\n"
     "          labelColors: [t.accent, t.ok, t.warn],\n"
     "          cellRadius: t.cardRadius,\n"
     "          cellBorderW: 0,\n"
     "          cellShadow: t.shadow,\n"
     "          // 稿（`dimensional_tablet_wide_engine.png`）三张白卡内文字**居中**\n"
     "          // （用户 2026-10-08 指正：标签/值/副行都居中）。\n"
     "          center: true,\n"
     "          icons: true,\n"
     "          gap: 8,\n"
     "        );"),
]
for a, b in subs:
    if a not in s:
        raise SystemExit('MISS(sig): %r' % a[:80])
    s = s.replace(a, b, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)

# ---- 3) 页头内边距 ----
C = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\chat.dart'
c = io.open(C, encoding='utf-8').read()
a3 = ("      padding: EdgeInsets.symmetric(\n"
      "        horizontal: metrics.msgPadH,\n"
      "        vertical: metrics.topPadV,\n"
      "      ),")
b3 = ("      // 页头左右内边距：稿实测**左 ≈16dp / 右 ≈10dp**（模型键左端 361dp、指标右端 965dp，\n"
      "      // 聊天栏 345..975dp）；用 msgPadH(24) 会让三项指标离右框 22dp（稿 10dp）——用户\n"
      "      // 2026-10-08 指正「上下文/金额/条数应紧贴右框」⇒ 页头单独收到 14dp。\n"
      "      padding: EdgeInsets.fromLTRB(metrics.msgPadH - 10, metrics.topPadV,\n"
      "          metrics.msgPadH - 10, metrics.topPadV),")
if a3 not in c:
    raise SystemExit('MISS(chat): padding')
c = c.replace(a3, b3, 1)
io.open(C, 'w', encoding='utf-8', newline='\n').write(c)

# ---- 4) PiChip 文本自适应缩放（不丢字） ----
R = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\primitives.dart'
d = io.open(R, encoding='utf-8').read()
a4 = ("                  Flexible(\n"
      "                    child: Text(\n"
      "                      label,\n"
      "                      maxLines: 1,\n"
      "                      overflow: TextOverflow.ellipsis,\n"
      "                      style: piText(\n"
      "                        t,\n"
      "                        size: fontSize,\n"
      "                        mono: mono,\n"
      "                        color: fg ??\n"
      "                            (accentText\n"
      "                                ? t.accentStrong\n"
      "                                : (selected ? t.text : t.text2)),\n"
      "                        weight: (fg != null || accentText) ? FontWeight.w600 : FontWeight.w400,\n"
      "                      ),\n"
      "                    ),\n"
      "                  ),")
b4 = ("                  Flexible(\n"
      "                    // 「逐个文字」优先：放不下时**缩放字号**，不用省略号丢字\n"
      "                    // （用户 2026-10-08：长 provider 如 `opencode-go · deepseek-v4-pro` 被截成 `…`）。\n"
      "                    child: FittedBox(\n"
      "                      fit: BoxFit.scaleDown,\n"
      "                      alignment: Alignment.centerLeft,\n"
      "                      child: Text(\n"
      "                        label,\n"
      "                        maxLines: 1,\n"
      "                        softWrap: false,\n"
      "                        style: piText(\n"
      "                          t,\n"
      "                          size: fontSize,\n"
      "                          mono: mono,\n"
      "                          color: fg ??\n"
      "                              (accentText\n"
      "                                  ? t.accentStrong\n"
      "                                  : (selected ? t.text : t.text2)),\n"
      "                          weight: (fg != null || accentText) ? FontWeight.w600 : FontWeight.w400,\n"
      "                        ),\n"
      "                      ),\n"
      "                    ),\n"
      "                  ),")
if a4 not in d:
    raise SystemExit('MISS(primitives): chip text')
d = d.replace(a4, b4, 1)
io.open(R, 'w', encoding='utf-8', newline='\n').write(d)
print('user-fix patch OK')
