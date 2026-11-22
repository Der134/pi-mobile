# -*- coding: utf-8 -*-
"""单套「第二轮」深度抓取：切主题（语义反查）→ 横屏 4pane / engine → 竖屏 engine。

用法：python pass_r2.py <NN> [phase]      phase 默认 r2（落 <NN>-<id>/<phase>/，保留历史轮次）
纪律：rail 坐标按 content-desc 现 dump 现取（不写死坐标）；选后必须语义反查主题名。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pi                      # noqa: E402
import pick                    # noqa: E402

N = int(sys.argv[1])
PHASE = sys.argv[2] if len(sys.argv) > 2 else 'r2'
D = pi.outdir(N) + os.sep + PHASE
os.makedirs(D, exist_ok=True)
TAG = os.path.relpath(D, pi.OUT)


def rail_tap(label, wait=1.6):
    """rail 项按 content-desc 前缀定位（宽<300 的小可点节点）。"""
    xml = pi.dump('rail_r2')
    for n in pi.clickables(xml):
        d = (n.get('content-desc') or '').strip()
        w, h = n['box'][2] - n['box'][0], n['box'][3] - n['box'][1]
        if w < 300 and h < 300 and d.startswith(label):
            pi.tap(n['cx'], n['cy'], wait)
            return True
    print('!! rail 未找到 %s' % label)
    return False


def select(n, retries=3):
    """设置 → 外观 → 选择主题 → 第 n 张卡；语义反查主题名。"""
    want = pi.spec(n)['nameZh']
    for attempt in range(retries + 1):
        pi.awake_foreground()
        if not rail_tap('设置', 1.8):
            continue
        xml = pi.dump('r2_settings')
        nav = pick.find(xml, '外观', region=(0, 300, 900, 2136))
        if not nav:
            print('!! 未找到「外观」（attempt %d）' % attempt)
            continue
        pi.tap(nav[0]['cx'], nav[0]['cy'], 1.6)
        xml2 = pi.dump('r2_appearance')
        btn = pick.find(xml2, '选择主题')
        if not btn:
            print('!! 未找到「选择主题」（attempt %d）' % attempt)
            continue
        pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)
        xml3 = pi.dump('r2_sheet')
        tgt = [c for c in pick.card_nodes(xml3) if c['num'] == n]
        for _ in range(4):
            if tgt:
                break
            pick.scroll_list(up=True, times=1)
            xml3 = pi.dump('r2_sheet_s')
            tgt = [c for c in pick.card_nodes(xml3) if c['num'] == n]
        if not tgt:
            print('!! 第 %02d 套不可见' % n)
            pick.close_sheet()
            continue
        print('tap card %02d box=%s' % (n, tgt[0]['box']))
        pi.tap(tgt[0]['cx'], tgt[0]['cy'], 1.5)
        pick.close_sheet(pi.dump('r2_after'))
        ok, how, _ = pick.verify(n)
        print('verify %02d want=%s -> hit=%s (%s)' % (n, want, ok, how))
        if ok:
            return True
    return False


def main():
    print('=== %02d %s (%s) phase=%s ===' % (N, pi.spec(N)['id'], pi.spec(N)['nameEn'], PHASE))
    if not select(N):
        print('!! 主题切换失败，终止')
        return 1
    if pi.rotate('landscape') != pi.LAND:
        print('!! 横屏失败')
        return 1
    rail_tap('聊天')
    img = pi.shot('wide_4pane.png', tag=TAG)
    print('wide_4pane %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    rail_tap('引擎', 2.0)
    img = pi.shot('wide_engine.png', tag=TAG)
    print('wide_engine %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    if pi.rotate('portrait') != pi.PORT:
        print('!! 竖屏失败')
        return 1
    rail_tap('引擎', 2.0)
    img = pi.shot('portrait.png', tag=TAG)
    print('portrait %s nonwhite=%.4f' % (img.size, pi.nonwhite(img)))
    pi.rotate('landscape')
    print('DONE -> %s' % D)
    return 0


if __name__ == '__main__':
    sys.exit(main())
