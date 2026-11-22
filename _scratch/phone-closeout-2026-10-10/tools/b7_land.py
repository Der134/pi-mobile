"""B7 判据④补跑：横屏团队面板（列表式 sheet）内滚动后复读自检回执行。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402
import b7  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[b7l] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def landscape_receipt(tag):
    sweep.reset_to_home(landscape=True)
    ph.tap(*sweep.LAND_NAV['聊天'], wait=1.8)
    xml = ph.dump(tag + '_chat')
    hits = ph.find(xml, '团队', clickable=True)
    if not hits:
        return None
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=1.6)
    for i in range(5):
        x2 = ph.dump(f'{tag}_sheet{i}')
        rows = [t for t in texts(x2) if '自检与安全探针' in t]
        if rows:
            return rows[0]
        ph.swipe(1600, 1300, 1600, 700, ms=350, wait=0.8)   # sheet 内向下滚
    return None


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b7l-start')

    # 1) 造失败态（黑洞代理 → 重启引擎 → 自检）
    b7.set_proxy(b7.PROXY)
    log('代理已设为 ' + b7.PROXY)
    b7.restart_engine()
    xml = b7.run_selftest()
    hero = b7.hero_line(xml)
    log('竖屏 hero 失败 = ' + repr(bool(hero) and '自检失败' in hero[0]))
    ph.shot('b7l_01_portrait_fail', tag='b7l')

    # 2) 横屏面板复读（含 sheet 内滚动）
    rec = landscape_receipt('b7l_land')
    log('横屏面板行 = ' + repr(rec))
    ph.shot('b7l_02_landscape_sheet', tag='b7l')
    ok4 = rec is not None and '自检失败' in rec and '上次自检' not in rec
    log('判据④（横屏面板行非旧成功）= ' + repr(ok4))

    # 3) 还原：竖屏 → 清代理 → 重启引擎
    ph.rotate('portrait', wait=2.0)
    sweep.reset_to_home()
    b7.set_proxy('')
    log('代理已清空')
    b7.restart_engine()
    ph.rotate('portrait', wait=1.0)

    with open(os.path.join(ph.OUT, 'b7_land.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
