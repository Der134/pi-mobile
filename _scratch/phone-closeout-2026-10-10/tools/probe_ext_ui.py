"""探明 extensions 子页结构（正确滚动方向：向下找行）。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402


def dump_show(tag, keys=None, maxn=200):
    xml = ph.dump(tag)
    print(f'=== {tag} ===')
    for n in ph.nodes(xml):
        t = ((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
        if not t:
            continue
        if keys and not any(k in t for k in keys):
            continue
        print('  ', n['box'], 'clk=', n.get('clickable'), repr(t[:150]))
    return xml


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.force_stop_launch()
    time.sleep(5)

    nav = ph.dump('extm_nav')
    hits = [n for n in ph.nodes(nav) if (n.get('content-desc') or '').startswith('设置')]
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=3.0)

    xml = None
    row = None
    for i in range(14):
        xml = ph.dump(f'extm_set_{i:02d}')
        row = [n for n in ph.nodes(xml)
               if (n.get('content-desc') or '').startswith('extensions（本地扩展路径）')]
        if row:
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if not row:
        raise SystemExit('EXTM-FAIL: extensions 行未找到')
    print('extensions 行 =', repr((row[0].get('content-desc') or '').replace('\n', '/')),
          row[0]['box'])
    ph.tap(row[0]['cx'], row[0]['cy'], wait=2.5)
    dump_show('extm_sub')
    ph.shot('extm_sub', tag='extm')


if __name__ == '__main__':
    main()
