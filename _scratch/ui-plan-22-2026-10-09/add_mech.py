# -*- coding: utf-8 -*-
"""收尾机制（用户 2026-10-09 批准加机制）：
① `PiThemeSpec.workdirBg`（15 的工作区框稿值 #D8E0D0；null ⇒ 沿用例 F-24 的 paneAlt）
② `PiThemeSpec.pillBg`（composer 少数派：05 = #FFFFFF、17 = #41144B；null ⇒ 沿用例 v1.1.67 的多数派=画布色）
"""
import re

SPEC = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\theme_specs.dart'
s = open(SPEC, encoding='utf-8').read()

# 1) 构造参数
if 'this.workdirBg' not in s:
    s = s.replace('    this.syntax = PiSyntaxPreset.vsDark,',
                  '    this.syntax = PiSyntaxPreset.vsDark,\n    this.workdirBg,\n    this.pillBg,', 1)
# 2) 字段声明
if 'final int? workdirBg;' not in s:
    s = s.replace('  final PiSyntaxPreset? syntax;',
                  '  final PiSyntaxPreset? syntax;\n\n'
                  '  /// 套级：工作区路径框底色（null ⇒ 用 `paneAlt`，即 F-24 的默认；15 稿为 `#D8E0D0`）。\n'
                  '  final int? workdirBg;\n\n'
                  '  /// 套级：输入 pill 底色（null ⇒ 用画布色，即 v1.1.67 按多数派的默认；05/17 稿为白/紫）。\n'
                  '  final int? pillBg;', 1)
open(SPEC, 'w', encoding='utf-8', newline='\n').write(s)

# 3) 按套赋值
blocks = re.split(r'(?=PiThemeSpec\()', open(SPEC, encoding='utf-8').read())
out, done = [], []
for b in blocks:
    m = re.search(r"id: '([^']+)'", b)
    if m:
        tid = m.group(1)
        if tid == 'organic':
            b, n = re.subn(r'(codeBg: 0xFF[0-9A-Fa-f]{6},\n)',
                           r'\1    workdirBg: 0xFFD8E0D0,\n', b, count=1)
            done.append('organic.workdirBg' if n else 'organic(锚点未命中)')
        if tid == 'exaggerated':
            b, n = re.subn(r'(codeBg: 0xFF[0-9A-Fa-f]{6},\n)',
                           r'\1    pillBg: 0xFFFFFFFF,\n', b, count=1)
            done.append('exaggerated.pillBg' if n else 'exaggerated(锚点未命中)')
        if tid == 'vaporwave':
            b, n = re.subn(r'(codeBg: 0xFF[0-9A-Fa-f]{6},\n)',
                           r'\1    pillBg: 0xFF41144B,\n', b, count=1)
            done.append('vaporwave.pillBg' if n else 'vaporwave(锚点未命中)')
    out.append(b)
open(SPEC, 'w', encoding='utf-8', newline='\n').write(''.join(out))
print('spec:', ', '.join(done))

# 4) 两个使用点
EP = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\engine_page.dart'
e = open(EP, encoding='utf-8').read()
old = '            color: t.bgPanel,'
if old in e and 't.spec.workdirBg' not in e:
    e = e.replace(old, '            // 套级覆盖（15 稿 `#D8E0D0`）；null ⇒ F-24 的 `paneAlt`。\n'
                       '            color: t.spec.workdirBg == null ? t.bgPanel : Color(t.spec.workdirBg!),', 1)
    open(EP, 'w', encoding='utf-8', newline='\n').write(e)
    print('engine_page: 已接 workdirBg')
else:
    print('engine_page: 未改动（%s）' % ('已接' if 't.spec.workdirBg' in e else '锚点未命中'))

CH = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\chat.dart'
c = open(CH, encoding='utf-8').read()
old2 = '''          // ⇒ 按用户 2026-10-09 决策**按多数派**改用画布色（原 `bgInput`）。
          color: t.bg,'''
if old2 in c and 't.spec.pillBg' not in c:
    c = c.replace(old2, '''          // ⇒ 按用户 2026-10-09 决策**按多数派**改用画布色（原 `bgInput`）；
          // 套级覆盖（05 稿白 `#FFFFFF` / 17 稿紫 `#41144B`）用 `spec.pillBg`，null ⇒ 画布色。
          color: t.spec.pillBg == null ? t.bg : Color(t.spec.pillBg!),''', 1)
    open(CH, 'w', encoding='utf-8', newline='\n').write(c)
    print('chat: 已接 pillBg')
else:
    print('chat: 未改动（%s）' % ('已接' if 't.spec.pillBg' in c else '锚点未命中'))
