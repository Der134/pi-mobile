# -*- coding: utf-8 -*-
"""按稿修正各套 `codeBg`（引擎日志 / 代码块底色）+ 日志文字按底色亮度自适应。

稿实测（`renders/<id>_tablet_wide_engine.png` y≈590–610 的实底横条）：
  04 #FFDE59 ｜ 07 #2563EB ｜ 08 #D7E3FC ｜ 10 #142249→#2251C1（取中间值 #1D3884）
  11 #FEF3C7 ｜ 13 #F1F5F9 ｜ 16 #FFD166（原 #1F1F1F 与稿不符）
  05/12/21 现值已与稿一致（#F1F1F1≈#F8F8F8 / #F5F0E6≈#F7F2E9 / #262624=#262624）
"""
import io
import re

SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
NEW = {
    'neubrutalism': ('0xFFFFDE59', '0xFFF5CE3F'),
    'dimensional': ('0xFF2563EB', '0xFF1D4ED8'),
    'softui': ('0xFFD7E3FC', '0xFFC3D3F7'),
    'hero': ('0xFF1D3884', '0xFF14224A'),
    'feature': ('0xFFFEF3C7', '0xFFFCE9A8'),
    'executive': ('0xFFF1F5F9', '0xFFE2E8F0'),
    'memphis': ('0xFFFFD166', '0xFFF5C24A'),
}

s = io.open(SPEC, encoding='utf-8').read()
blocks = list(re.finditer(r'\n  PiThemeSpec\(', s))
# 从后往前改，避免位移
for m in reversed(blocks):
    start = m.start()
    end = s.find('\n  PiThemeSpec(', start + 10)
    end = len(s) if end == -1 else end
    body = s[start:end]
    mid = re.search(r"id: '([a-z0-9]+)'", body)
    if not mid:
        continue
    tid = mid.group(1)
    if tid not in NEW:
        continue
    cb, ch = NEW[tid]
    if re.search(r'codeBg:', body):
        body2 = re.sub(r'codeBg: 0x[0-9A-Fa-f]{8}', 'codeBg: %s' % cb, body, count=1)
        body2 = re.sub(r'codeHead: 0x[0-9A-Fa-f]{8}', 'codeHead: %s' % ch, body2, count=1) \
            if re.search(r'codeHead:', body2) else body2
    else:
        anchor = re.search(r'\n(    errorSoft: 0x[0-9A-Fa-f]{8},\n)', body)
        if not anchor:
            raise SystemExit('no anchor in %s' % tid)
        ins = ('\n    // 引擎日志 / 代码块底色（**逐套按稿采样**：`renders/%s_tablet_wide_engine.png`\n'
               '    // y≈590–610 的实底横条）——此前的浅色兜底 #262624 是深色，与稿不符。\n'
               '    codeBg: %s,\n    codeHead: %s,\n' % (tid, cb, ch))
        body2 = body[:anchor.end(1)] + ins + body[anchor.end(1):]
    s = s[:start] + body2 + s[end:]
io.open(SPEC, 'w', encoding='utf-8', newline='\n').write(s)
print('theme_specs codeBg patched')

# ---- 日志文字按底色亮度自适应 ----
P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\engine_page.dart'
e = io.open(P, encoding='utf-8').read()
a = ("  TextSpan _logSpan(PiTokens t, String line) {\n"
     "    final base = piText(t, size: 10.5, mono: true, height: 1.9, color: t.text2);")
b = ("  TextSpan _logSpan(PiTokens t, String line) {\n"
     "    // 底色可能是彩色实底（如 07 强调蓝 / 04·16 黄）：文字按 **codeBg 亮度**自适应，\n"
     "    // 否则深底 + 深字不可读（用户 2026-10-08 报 07「色彩很多地方不对」的连带面）。\n"
     "    final onDark = t.codeBg.computeLuminance() < 0.5;\n"
     "    final cMain = onDark ? Colors.white : t.text2;\n"
     "    final cDim = onDark ? Colors.white70 : t.text3;\n"
     "    final base = piText(t, size: 10.5, mono: true, height: 1.9, color: cMain);")
if a not in e:
    raise SystemExit('MISS(logSpan head)')
e = e.replace(a, b, 1)
e = e.replace("          text: '${ts.group(1)} ', style: base.copyWith(color: t.text3)));",
              "          text: '${ts.group(1)} ', style: base.copyWith(color: cDim)));", 1)
e = e.replace("                  Text('（暂无日志）',\n"
              "                      style: piText(t,\n"
              "                          size: 10.5, mono: true, height: 1.9, color: t.text3))",
              "                  Text('（暂无日志）',\n"
              "                      style: piText(t,\n"
              "                          size: 10.5, mono: true, height: 1.9,\n"
              "                          color: t.codeBg.computeLuminance() < 0.5\n"
              "                              ? Colors.white70\n"
              "                              : t.text3))", 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(e)
print('engine_page log colors patched')
