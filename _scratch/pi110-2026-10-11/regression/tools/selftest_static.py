# -*- coding: utf-8 -*-
"""自测（**不碰设备**）：用历史 dump 校验解析/匹配逻辑；用旧选择器截图校验采样逻辑。

用途：证明「坐标全部从 dump 取」这条纪律的代码路径可用，且预期判据（rail 4 项、
主题卡编号解析、采样函数）在真实数据上成立。
输出：selftest.txt（UTF-8）
"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402

ROOT = r'F:\workspace\pi-mobile'
OLD_SHOTS = os.path.join(ROOT, r'_scratch\pi110-2026-10-11\shots')
CO_SHOTS = os.path.join(ROOT, r'_scratch\tablet-closeout-2026-10-10\shots')
OUTF = os.path.join(rh.REG, 'tools', 'selftest.txt')
LINES = []


def w(m):
    LINES.append(str(m))
    print(str(m).encode('ascii', 'replace').decode('ascii'))


def load(p):
    if not os.path.exists(p):
        return None
    return io.open(p, encoding='utf-8', errors='ignore').read()


def t_rail():
    xml = load(os.path.join(OLD_SHOTS, 'es_nav.xml'))
    if xml is None:
        w('[skip] es_nav.xml 不存在')
        return
    rails = [n for n in rh.nodes(xml) if n.get('clickable') == 'true'
             and (n.get('content-desc') or '').strip() in ('聊天', '会话', '引擎', '设置')]
    info = [[(n.get('content-desc') or '').strip(), n['box'], n['cx'], n['cy']] for n in rails]
    w('[rail] 命中 %d 项: %s' % (len(rails), info))
    ok = len(rails) == 4 and all(n['cx'] < 400 for n in rails)
    w('[rail] 判据「底栏 4 项且都在左侧栏」= %s' % ('PASS' if ok else 'FAIL'))


def t_composer():
    xml = load(os.path.join(OLD_SHOTS, 'es_nav.xml'))
    comp = [n for n in rh.nodes(xml) if 'EditText' in (n.get('class') or '')]
    w('[composer] EditText 命中=%d %s' % (len(comp), [(n['box'], n.get('hint')) for n in comp]))
    w('[composer] 判据「class=EditText 可定位」= %s' % ('PASS' if comp else 'FAIL'))


def t_model_picker():
    xml = load(os.path.join(OLD_SHOTS, 'nf_picker.xml')) or load(os.path.join(OLD_SHOTS, 'nf_nav_设置.xml'))
    if xml is None:
        w('[skip] nf_picker.xml 不存在')
        return
    sc = rh.scrims(xml)
    w('[picker] Scrim=%s' % [(n['box'], n['cx'], n['cy']) for n in sc])
    models = [rh.blob(n).replace('\n', ' / ') for n in rh.nodes(xml)
              if __import__('re').search(r'^[a-z0-9_.\-]+/[A-Za-z0-9_.\-]+', (n.get('content-desc') or '').strip())]
    w('[picker] 模型行解析=%d 例=%s' % (len(models), models[:3]))
    w('[picker] 含 claude-haiku-5-5 = %s' % any('claude-haiku-5-5' in m for m in models))
    hit = rh.find(xml, 'Scrim')
    w('[picker] find(Scrim) 不筛 clickable 时命中=%d' % len(hit))


def t_theme_rows():
    xml = load(os.path.join(CO_SHOTS, 'r1_appearance.xml'))
    if xml is None:
        w('[skip] r1_appearance.xml 不存在')
        return
    n, name = rh.theme_row(xml)
    w('[theme-row] App 主题行 = %s 当前=%r（期望语义：外观组「App 主题（当前：<名>）」）' % (
        (n['box'] if n else None), name))
    b = rh.find(xml, '选择主题', clickable=True)
    w('[theme-row] 「选择主题」可点按钮命中=%d %s' % (len(b), [x['box'] for x in b]))


def t_theme_cards():
    xml = load(os.path.join(CO_SHOTS, 'r1_sheet.xml'))
    if xml is None:
        w('[skip] r1_sheet.xml（旧主题选择器 dump）不存在')
        return
    import re
    cards = []
    for n in rh.nodes(xml):
        m = re.match(r'\s*(\d{2})\b', n.get('content-desc') or '')
        if m and n.get('clickable') == 'true':
            n['num'] = int(m.group(1))
            cards.append(n)
    cards.sort(key=lambda n: n['num'])
    w('[theme-cards] 旧 dump 解析到 %d 张卡: %s' % (len(cards), [c['num'] for c in cards]))
    w('[theme-cards] desc 样例: %r' % ((cards[0].get('content-desc') or '') if cards else ''))


def t_sample():
    p = os.path.join(CO_SHOTS, 'r1_sheet.png')
    if not os.path.exists(p):
        w('[skip] r1_sheet.png 不存在')
        return
    from PIL import Image
    img = Image.open(p).convert('RGB')
    w('[sample] 旧选择器截图 size=%s' % (img.size,))
    w('[sample] med(200,300) = %s' % (rh.med(img, 200, 300, 8),))
    w('[sample] nonwhite = %.4f' % rh.nonwhite(img))


def t_specs():
    for n in (1, 2, 3, 21, 22):
        s = rh.spec(n)
        w('[spec] %02d id=%s nameZh=%s canvas=%s accent=%s' % (n, s['id'], s['nameZh'], s['canvas'], s['accent']))


def t_guard():
    """安全门代码路径：不连设备的前提下，验证「前台不含包名 ⇒ SystemExit」分支。"""
    class FakePi(object):
        pass
    real = rh.pi
    try:
        rh.pi = type('P', (), {'focused': staticmethod(lambda: 'Window{ u0 com.android.vending/com.android.vending.AssetBrowserActivity}'),
                               'shot_size': staticmethod(lambda: (2136, 3200))})()
        rh.focused = lambda: 'Window{ u0 com.android.vending/com.android.vending.AssetBrowserActivity}'
        try:
            rh.gate('selftest')
            w('[guard] FAIL：前台非目标包时未拦截')
        except SystemExit as e:
            w('[guard] PASS：前台非 com.pipocket.pipoc ⇒ %s' % e)
    finally:
        rh.pi = real


def main():
    w('=== 回归脚本自测（不接设备）%s ===' % '')
    w('脚本：rh.py / run.py；SPECS=%d 套' % len(rh.SPECS))
    t_specs()
    t_rail()
    t_composer()
    t_model_picker()
    t_theme_rows()
    t_theme_cards()
    t_sample()
    t_guard()
    with io.open(OUTF, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(LINES) + '\n')
    w('自测输出 = %s' % OUTF)


if __name__ == '__main__':
    main()
