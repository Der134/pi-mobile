# -*- coding: utf-8 -*-
"""v1.1.53 补丁：窄槽自适应（去表情/缩字号）+ 18 极光压暗 + 20 VU 改横向刻度条。

依据：`PANEBANDS-05-13.png` / `PANEBANDS-14-22.png`（4pane 引擎栏窄槽逐套复核）
      + `BANDS-post-14-22.png`（18 极光容器过亮、20 VU 画成大弧）。
"""
import io

p = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_signature.dart'
s = io.open(p, encoding='utf-8').read()

# ---------------------------------------------------------------- 1) _renderSkin 窄槽自适应
old_head = """  /// 通用渲染：`blocks=true` ⇒ 三个独立块；否则 ⇒ 一张容器卡 + 内部三格。
  Widget _renderSkin(PiTokens t, _TelSkin s) {
    final tel = _triad();
    Color pick(List<Color>? l, int i, Color fallback) =>
        (l != null && i < l.length) ? l[i] : fallback;

    Widget cell(int i) {"""
new_head = """  /// 通用渲染：`blocks=true` ⇒ 三个独立块；否则 ⇒ 一张容器卡 + 内部三格。
  ///
  /// **窄槽自适应**（`maxWidth < 420`：四栏引擎栏 / 手机右列）：去掉表情、字号降一档、
  /// 内边距与格距收紧 —— 真实值（如 `431MB`）比稿里的演示值（`68MB`）长，不收紧会被省略
  /// （2026-10-08 `PANEBANDS-*.png` 实测：06/07/08/13/16/19 曾显示 `431…`）。
  Widget _renderSkin(PiTokens t, _TelSkin s) => LayoutBuilder(builder: (ctx, c) {
        final compact = c.maxWidth < 420;
        return _renderSkinBody(t, s, compact);
      });

  Widget _renderSkinBody(PiTokens t, _TelSkin s, bool compact) {
    final tel = _triad();
    Color pick(List<Color>? l, int i, Color fallback) =>
        (l != null && i < l.length) ? l[i] : fallback;
    final double labelSize = compact ? (s.labelSize - 1).clamp(7, 20) : s.labelSize;
    final double valueSize = compact ? (s.valueSize - 2).clamp(9, 24) : s.valueSize;
    final double subSize = compact ? (s.subSize - 1).clamp(6.5, 20) : s.subSize;
    final double gap = compact ? 5 : s.gap;

    Widget cell(int i) {"""
assert old_head in s
s = s.replace(old_head, new_head, 1)

# cell 内部：padding / 图标 / 字号 / 间距
subs = [
    ("      return Container(\n        padding: s.cellPad,",
     "      return Container(\n        padding: compact ? const EdgeInsets.fromLTRB(6, 6, 6, 7) : s.cellPad,"),
    ("                style: piText(t,\n                    size: s.labelSize,",
     "                style: piText(t,\n                    size: labelSize,"),
    ("            SizedBox(height: s.tight ? 3 : 4),",
     "            SizedBox(height: compact ? 2 : (s.tight ? 3 : 4)),"),
    ("                if (s.icons) ...[\n                  Text(s.iconChars[i], style: piText(t, size: s.tight ? 9 : 11, color: valueC)),\n                  const SizedBox(width: 4),\n                ],",
     "                // 窄槽**去掉表情**（同 04 neubrutalism 的既有口径），否则真实值被挤成省略号\n"
     "                if (s.icons && !compact) ...[\n                  Text(s.iconChars[i], style: piText(t, size: s.tight ? 9 : 11, color: valueC)),\n                  const SizedBox(width: 4),\n                ],"),
    ("                      style: piText(t,\n                          size: s.valueSize,",
     "                      style: piText(t,\n                          size: valueSize,"),
    ("                style: piText(t, size: s.subSize, mono: s.valueMono, color: subC)),",
     "                style: piText(t, size: subSize, mono: s.valueMono, color: subC)),"),
    ("          if (i > 0) SizedBox(width: s.gap),",
     "          if (i > 0) SizedBox(width: gap),"),
    # 容器表头：窄槽用短标题 + 缩字号
    ("              if (s.title != null)\n                s.titleBg == null\n                    ? Text(s.title!,",
     "              if (s.title != null)\n                s.titleBg == null\n                    ? Text((compact && s.titleCompact != null) ? s.titleCompact! : s.title!,"),
    ("                            size: s.titleSize,\n                            mono: s.titleMono,\n                            weight: FontWeight.w800,\n                            letterSpacing: s.titleSpacing,\n                            color: s.titleColor ?? t.text2))",
     "                            size: compact ? s.titleSize - 1 : s.titleSize,\n                            mono: s.titleMono,\n                            weight: FontWeight.w800,\n                            letterSpacing: s.titleSpacing,\n                            color: s.titleColor ?? t.text2))"),
    ("                        child: Text(s.title!,\n                            style: piText(t,\n                                size: s.titleSize,",
     "                        child: Text((compact && s.titleCompact != null) ? s.titleCompact! : s.title!,\n                            style: piText(t,\n                                size: compact ? s.titleSize - 1 : s.titleSize,"),
    ("              if (s.right != null)\n                Text(s.right!,",
     "              if (s.right != null && !(compact && c.maxWidth < 360))\n                Text((compact && s.rightCompact != null) ? s.rightCompact! : s.right!,"),
]

for a, b in subs:
    if a not in s:
        raise SystemExit('MISS(renderSkin): %r' % a[:80])
    s = s.replace(a, b, 1)

# ---------------------------------------------------------------- 2) 05 巨型块窄槽自适应
old_ex = """  Widget _telExaggerated(PiTokens t) {
    final tel = _triad();
    return Container(
      padding: const EdgeInsets.fromLTRB(16, 10, 14, 10),"""
new_ex = """  Widget _telExaggerated(PiTokens t) => LayoutBuilder(builder: (ctx, c) {
        final narrow = c.maxWidth < 420;
        return _telExaggeratedBody(t, narrow);
      });

  Widget _telExaggeratedBody(PiTokens t, bool narrow) {
    final tel = _triad();
    return Container(
      padding: narrow ? const EdgeInsets.fromLTRB(10, 8, 8, 8) : const EdgeInsets.fromLTRB(16, 10, 14, 10),"""
assert old_ex in s
s = s.replace(old_ex, new_ex, 1)

subs2 = [
    ("        Text(tel[0].$2,\n            style: piTitle(t, size: 26, weight: FontWeight.w800, color: t.text, applyScale: false)),\n        const SizedBox(width: 16),",
     "        Text(tel[0].$2,\n            style: piTitle(t,\n                size: narrow ? 16 : 26,\n                weight: FontWeight.w800,\n                color: t.text,\n                applyScale: false)),\n        SizedBox(width: narrow ? 8 : 16),"),
    ("              Text('⚡ RPC 延迟 · ${tel[0].$3}',\n                  maxLines: 1,\n                  overflow: TextOverflow.ellipsis,\n                  style: piText(t, size: 10, weight: FontWeight.w600, color: t.text2)),\n              const SizedBox(height: 3),\n              Text('● ${tel[1].$2} · ● ${tel[2].$2} MCP (${tel[2].$3})',",
     "              Text(narrow ? '⚡ RPC 延迟' : '⚡ RPC 延迟 · ${tel[0].$3}',\n                  maxLines: 1,\n                  overflow: TextOverflow.ellipsis,\n                  style: piText(t, size: narrow ? 9 : 10, weight: FontWeight.w600, color: t.text2)),\n              SizedBox(height: narrow ? 2 : 3),\n              Text(narrow\n                  ? '● ${tel[1].$2} · ● ${tel[2].$2} MCP'\n                  : '● ${tel[1].$2} · ● ${tel[2].$2} MCP (${tel[2].$3})',"),
    ("        Container(\n            width: 9,\n            height: 9,\n            decoration: BoxDecoration(color: t.accent, shape: BoxShape.circle)),",
     "        Container(\n            width: narrow ? 7 : 9,\n            height: narrow ? 7 : 9,\n            decoration: BoxDecoration(color: t.accent, shape: BoxShape.circle)),"),
]
for a, b in subs2:
    if a not in s:
        raise SystemExit('MISS(telExaggerated): %r' % a[:80])
    s = s.replace(a, b, 1)

# ---------------------------------------------------------------- 3) 18 极光容器压暗
old_au = """          shellGradient: LinearGradient(
            colors: [
              t.spec.alt2 == null ? t.accent : Color(t.spec.alt2!),
              t.spec.alt1 == null ? t.accentStrong : Color(t.spec.alt1!),
            ],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),"""
new_au = """          // 稿的容器是**深空底色 + 极光微光**（`aurora_tablet_wide_engine.png`：底 ≈ `#101626`），
          // 不能用 alt 原色直接铺（首版铺成亮紫→亮青，真机整块过曝）。
          shellGradient: LinearGradient(
            colors: [
              Color.alphaBlend(
                  (t.spec.alt2 == null ? t.accent : Color(t.spec.alt2!)).withValues(alpha: .18),
                  t.bgRaised),
              Color.alphaBlend(
                  (t.spec.alt1 == null ? t.accentStrong : Color(t.spec.alt1!)).withValues(alpha: .18),
                  t.bgRaised),
            ],
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
          ),"""
assert old_au in s
s = s.replace(old_au, new_au, 1)

# ---------------------------------------------------------------- 4) 20 VU 改横向刻度条
old_vu = """              SizedBox(
                height: 22,
                child: CustomPaint(
                  painter: _VuPainter(
                      ratio: r,
                      fg: t.spec.alt2 == null ? t.errText : Color(t.spec.alt2!),
                      bg: t.border,
                      needle: t.text),"""
new_vu = """              SizedBox(
                height: 22,
                child: CustomPaint(
                  painter: _TickBarPainter(
                      ratio: r,
                      track: t.bgRaised,
                      ink: t.spec.alt2 == null ? t.errText : Color(t.spec.alt2!),
                      tick: t.text3),"""
assert old_vu in s
s = s.replace(old_vu, new_vu, 1)

# 追加 _TickBarPainter
old_tail = """  @override
  bool shouldRepaint(covariant _VuPainter old) =>
      old.ratio != ratio || old.fg != fg || old.bg != bg;
}"""
new_tail = old_tail + """

/// 20 拟物：**横向刻度条**（稿 `skeuomorphic_tablet_wide_engine.png` 的两条 VU 是「内凹轨道 +
/// 刻度线 + 红色读数条」，不是圆弧指针 —— 首版画成弧被逐套复核打回）。
class _TickBarPainter extends CustomPainter {
  _TickBarPainter({required this.ratio, required this.track, required this.ink, required this.tick});

  final double ratio;
  final Color track, ink, tick;

  @override
  void paint(Canvas canvas, Size size) {
    final h = size.height;
    final mid = h / 2;
    final r = RRect.fromRectAndRadius(
      Rect.fromLTWH(0, mid - h * .30, size.width, h * .60),
      Radius.circular(h * .18),
    );
    canvas.drawRRect(r, Paint()..color = track);
    final p = Paint()
      ..color = tick.withValues(alpha: .55)
      ..strokeWidth = 1;
    for (var i = 0; i <= 10; i++) {
      final x = size.width * i / 10;
      final long = i % 5 == 0;
      canvas.drawLine(Offset(x, mid - (long ? h * .24 : h * .13)),
          Offset(x, mid + (long ? h * .24 : h * .13)), p);
    }
    canvas.drawLine(
      Offset(size.width * .06, mid),
      Offset(size.width * (.06 + .88 * ratio.clamp(0.0, 1.0)), mid),
      Paint()
        ..color = ink
        ..strokeWidth = h * .16
        ..strokeCap = StrokeCap.round,
    );
  }

  @override
  bool shouldRepaint(covariant _TickBarPainter old) => old.ratio != ratio || old.ink != ink;
}"""
assert old_tail in s
s = s.replace(old_tail, new_tail, 1)

# ---------------------------------------------------------------- 5) _TelSkin 新增两个字段
s = s.replace("    this.title,\n    this.titleBg,", "    this.title,\n    this.titleCompact,\n    this.titleBg,", 1)
s = s.replace("    this.right,\n    this.rightColor,", "    this.right,\n    this.rightCompact,\n    this.rightColor,", 1)
s = s.replace("  final String? title;\n  final Color? titleBg;",
              "  final String? title;\n\n  /// 窄槽（<420dp）用的短标题（稿的长标题在四栏引擎栏会被省略）。\n  final String? titleCompact;\n  final Color? titleBg;", 1)
s = s.replace("  final String? right;\n  final Color? rightColor;",
              "  final String? right;\n  final String? rightCompact;\n  final Color? rightColor;", 1)

# 给长标题的几套补 titleCompact / rightCompact
compact_subs = [
    ("          title: 'COMMANDING TELEMETRY',\n          titleColor: Colors.white,",
     "          title: 'COMMANDING TELEMETRY',\n          titleCompact: 'COMMANDING',\n          titleColor: Colors.white,"),
    ("          right: facts.running ? 'pi ${facts.piVersion} Ready' : 'pi ${facts.piVersion}',\n          rightColor: Colors.white70,",
     "          right: facts.running ? 'pi ${facts.piVersion} Ready' : 'pi ${facts.piVersion}',\n          rightCompact: 'pi ${facts.piVersion}',\n          rightColor: Colors.white70,"),
    ("          title: '✦ 综合遥测指标组 ✦',",
     "          title: '✦ 综合遥测指标组 ✦',\n          titleCompact: '✦ 遥测指标组 ✦',"),
    ("          title: '✅ 生态能效遥测',",
     "          title: '✅ 生态能效遥测',\n          titleCompact: '✅ 能效遥测',"),
    ("          right: '${facts.agents} 智能体活跃',\n          cellBg: t.bgRaised,",
     "          right: '${facts.agents} 智能体活跃',\n          rightCompact: '${facts.agents} 活跃',\n          cellBg: t.bgRaised,"),
    ("          title: '✦ AURORA TELEMETRY',",
     "          title: '✦ AURORA TELEMETRY',\n          titleCompact: '✦ AURORA',"),
    ("          right: '${facts.agents} Agents Active',",
     "          right: '${facts.agents} Agents Active',\n          rightCompact: '${facts.agents} Active',"),
    ("          title: 'PiPoC 遥测',",
     "          title: 'PiPoC 遥测',\n          titleCompact: 'PiPoC',"),
    ("          title: '● Codex 遥测指标',",
     "          title: '● Codex 遥测指标',\n          titleCompact: '● Codex 遥测',"),
]
for a, b in compact_subs:
    if a not in s:
        raise SystemExit('MISS(compact): %r' % a[:70])
    s = s.replace(a, b, 1)

# 20 拟物：窄槽把铭牌文字缩短（`ANALOG STUDIO VU` 在四栏引擎栏被省略）
s = s.replace("  Widget _telSkeuo(PiTokens t) {\n    final tel = _triad();",
              "  Widget _telSkeuo(PiTokens t) => LayoutBuilder(builder: (ctx, c) {\n"
              "        return _telSkeuoBody(t, c.maxWidth < 420);\n      });\n\n"
              "  Widget _telSkeuoBody(PiTokens t, bool narrow) {\n    final tel = _triad();", 1)
s = s.replace("              child: Text('ANALOG STUDIO VU',",
              "              child: Text(narrow ? 'ANALOG VU' : 'ANALOG STUDIO VU',", 1)

# 21 pipoc 的右侧文字（通用行）
s = s.replace("          titleBg: t.accent,\n          titleColor: white,\n          right: '${facts.agents} 智能体活跃',",
              "          titleBg: t.accent,\n          titleColor: white,\n          right: '${facts.agents} 智能体活跃',\n          rightCompact: '${facts.agents} 活跃',", 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('v1.1.53 patch OK')
