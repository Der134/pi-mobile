# -*- coding: utf-8 -*-
"""03 滚动模型选择器：枚举全量行 + 统计 NEW；随后点 Scrim 关闭并复读模型 chip。只看不选。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tb  # noqa: E402


def rows(px):
    out = []
    for n in tb.nodes(px):
        d = n.get('content-desc') or ''
        if n.get('clickable') == 'true' and '/' in d and 'Scrim' not in d:
            out.append((d, n['box']))
    return out


def main():
    tb.log('--- S3 scroll picker ---')
    seen = {}
    for i in range(6):
        px = tb.dump('03_picker_%02d' % i)
        r = rows(px)
        tb.log('ITER %d rows=%d' % (i, len(r)))
        with open(os.path.join(tb.SHOTS, '03_picker_%02d_descs.txt' % i), 'w',
                  encoding='utf-8') as f:
            for d, box in r:
                f.write('%r box=%s\n' % (d, box))
        for d, box in r:
            seen[d] = box
        # 上滑列表（在 sheet 内部）
        tb.swipe(1068, 2900, 1068, 1700, ms=350, wait=1.0)
    tb.log('TOTAL_UNIQUE_ROWS=%d' % len(seen))
    with open(os.path.join(tb.SHOTS, '03_all_rows.txt'), 'w', encoding='utf-8') as f:
        for d in seen:
            f.write('%r\n' % d)
    new_rows = [d for d in seen if '\nNEW' in d or d.endswith('NEW')]
    tb.log('ROWS_WITH_NEW=%d' % len(new_rows))
    for d in new_rows:
        tb.log('  NEWROW %r' % d)
    luna = [d for d in seen if 'luna' in d.lower()]
    tb.log('LUNA_ROWS=%d %r' % (len(luna), luna))
    tb.shot('03_picker_scrolled')

    # 回到顶部再关闭：点 Scrim（sheet 上方空白）
    px = tb.dump('03b_before_close')
    scrim = tb.find(px, 'Scrim', clickable=True)
    tb.log('SCRIM=%d' % len(scrim))
    if scrim:
        tb.tap(scrim[0]['cx'], min(scrim[0]['box'][1] + 200, 900), wait=2.0)
    else:
        tb.tap(1068, 300, wait=2.0)
    tb.assert_foreground('s3-after-close')
    img = tb.shot('03_closed')
    tb.log('CLOSED_SHOT nonwhite=%s' % tb.nonwhite(img))
    px = tb.dump('03c_chat_after_close')
    scrim2 = tb.find(px, 'Scrim')
    tb.log('SCRIM_AFTER_CLOSE=%d' % len(scrim2))
    chip = [n for n in tb.find(px, 'deepseek-flash', clickable=True)]
    tb.log('CHIP_AFTER=%r' % [n.get('content-desc') for n in chip])
    model_rows = [n.get('content-desc') for n in tb.nodes(px)
                  if n.get('clickable') == 'true' and '/' in (n.get('content-desc') or '')]
    tb.log('MODEL_ROWS_VISIBLE_AFTER=%r' % model_rows)


if __name__ == '__main__':
    main()
