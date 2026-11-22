# -*- coding: utf-8 -*-
"""一次性补丁：把 theme_signature.dart 里用错的令牌 getter / 未用参数补齐。"""
import io

p = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_signature.dart'
s = io.open(p, encoding='utf-8').read()

subs = [
    ("          shellBg: t.soft,\n          shellBorder: t.accent.withValues(alpha: .55),",
     "          shellBg: t.bgSoft,\n          shellBorder: t.accent.withValues(alpha: .55),"),
    ("          shellBg: t.soft,\n          shellBorder: t.accentStrong,",
     "          shellBg: t.bgSoft,\n          shellBorder: t.accentStrong,"),
    ("        badge: facts.selfTest,\n        badgeBg: t.accent,\n        badgeFg: t.btnText,",
     "        titleBg: facts.selfTest == null ? null : t.accent,\n"
     "        title: facts.selfTest == null\n"
     "            ? _telemetryTitle(t)\n"
     "            : '${_telemetryTitle(t)} · ${facts.selfTest}',"),
    ("      decoration: BoxDecoration(\n        color: t.card,\n"
     "        border: Border.all(color: t.accentStrong, width: 1.5),\n      ),",
     "      decoration: BoxDecoration(\n        color: t.bgRaised,\n"
     "        border: Border.all(color: t.accentStrong, width: 1.5),\n      ),"),
    ("          cellRadius: 6,\n          cellBorderW: 0,\n          center: true,\n"
     "          icons: true,\n          gap: 8,\n        );\n      // 07 多维分层",
     "          cellRadius: 6,\n          cellBorderW: 0,\n          center: true,\n"
     "          icons: true,\n          gap: 8,\n          labelSize: 10,\n          tight: true,\n"
     "          iconChars: const ['⚡', '🧠', '📦'],\n        );\n      // 07 多维分层"),
    ("          labelColor: t.text2,\n          valueColor: t.ok,\n          subColor: t.ok,\n"
     "          icons: false,\n          gap: 8,",
     "          labelColor: t.text2,\n          labelWeight: FontWeight.w800,\n"
     "          valueColor: t.ok,\n          subColor: t.ok,\n          icons: false,\n          gap: 8,"),
    ("          valueSize: 20,\n          subColor: t.text3,\n          icons: false,",
     "          valueSize: 20,\n          subColor: t.text3,\n          subSize: 8.5,\n          icons: false,"),
    ("          cellBg: Colors.white.withValues(alpha: .10),\n"
     "          cellBorder: Colors.white.withValues(alpha: .18),",
     "          cellGradient: LinearGradient(\n"
     "            colors: [Colors.white.withValues(alpha: .16), Colors.white.withValues(alpha: .06)],\n"
     "            begin: Alignment.topLeft,\n            end: Alignment.bottomRight,\n          ),\n"
     "          cellBorder: Colors.white.withValues(alpha: .18),"),
    ("          cellRadius: 8,\n          labelColor: t.text3,\n          icons: true,\n        );\n"
     "      // 22 PiPoG",
     "          cellRadius: 8,\n          labelColor: t.text3,\n          valueMono: false,\n"
     "          icons: true,\n        );\n      // 22 PiPoG"),
    ("          cellRadius: 8,\n          labelColor: t.text3,\n          icons: true,\n        );\n"
     "      default:",
     "          cellRadius: 8,\n          labelColor: t.text3,\n          labelMono: true,\n"
     "          labelSpacing: .4,\n          icons: true,\n        );\n      default:"),
]

for a, b in subs:
    if a not in s:
        raise SystemExit('MISS: %r' % a[:80])
    s = s.replace(a, b, 1)

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched OK')
