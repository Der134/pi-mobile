# -*- coding: utf-8 -*-
"""主题选择器驱动：打开选择器 → 按 dump 的 content-desc 定位目标主题卡 → 点击 → 用 canvas 采样反查是否真的生效。

用法：
  python pick.py open           打开选择器并 dump 全部卡片（校准用）
  python pick.py select <NN>    选中第 NN 套（05..22）
  python pick.py close          关闭选择器
纪律：每次点击前重新 dump；选后必须 canvas 反查（Δ≤12 才算命中）。
"""
import io
import os
import re
import sys
import time

import pi

RAIL_SETTINGS = (95, 772)
REPORT = os.path.join(pi.OUT, 'shots', 'pick_report.txt')


def log(msg):
    with io.open(REPORT, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')
    print(msg.encode('ascii', 'replace').decode('ascii'))


def find(xml, *keys, region=None, clickable=True):
    """按 content-desc / text 子串找节点（keys 全部命中）。"""
    out = []
    for n in pi.nodes(xml):
        if clickable and n.get('clickable') != 'true':
            continue
        blob = (n.get('content-desc') or '') + '\n' + (n.get('text') or '')
        if all(k in blob for k in keys):
            if region:
                x1, y1, x2, y2 = region
                if not (x1 <= n['cx'] <= x2 and y1 <= n['cy'] <= y2):
                    continue
            out.append(n)
    return out


def go_settings():
    pi.awake_foreground()
    pi.tap(*RAIL_SETTINGS, 1.8)
    return pi.dump('pick_settings')


def open_picker():
    xml = go_settings()
    nav = find(xml, '外观', region=(0, 300, 900, 2136))
    if not nav:
        log('!! 未找到「外观」导航项')
        return None
    pi.tap(nav[0]['cx'], nav[0]['cy'], 1.6)
    xml2 = pi.dump('pick_appearance')
    btn = find(xml2, '选择主题')
    if not btn:
        log('!! 未找到「选择主题」按钮；候选：')
        for n in pi.clickables(xml2):
            log('   %s desc=%r' % (n['box'], (n.get('content-desc') or '')[:40]))
        return None
    pi.tap(btn[0]['cx'], btn[0]['cy'], 2.0)
    return pi.dump('pick_sheet')


def card_nodes(xml):
    """选择器内的主题卡：desc 里带两位编号（01..22）。"""
    out = []
    for n in pi.clickables(xml):
        d = n.get('content-desc') or ''
        m = re.match(r'\s*(\d{2})\b', d)
        if m:
            n['num'] = int(m.group(1))
            out.append(n)
    return sorted(out, key=lambda n: n['num'])


PROBE_PTS = [(x, y) for x in (300, 600, 900, 1300, 1700, 2100, 2500, 2950)
             for y in (250, 500, 800, 1100, 1400, 1700, 2000)]


def canvas_probe():
    """在设置页取多个探针点（页面底色/卡片色/导航底色都会命中主题令牌）。"""
    img = pi.shot('pick_probe.png')
    return img, [pi.med(img, x, y, 8) for x, y in PROBE_PTS]


def verify_by_name(n):
    """语义反查（首选）：设置页「外观」组的 `App 主题（当前：<nameZh>）` 行会作为
    content-desc 暴露 ⇒ 直接读当前主题名，比色值探针可靠（浅色主题间 Δ 太小，07 曾因此误判失败）。"""
    xml = pi.dump('verify_name')
    want = pi.spec(n)['nameZh']
    for node in pi.nodes(xml):
        d = (node.get('content-desc') or '') + '\n' + (node.get('text') or '')
        if 'App 主题' in d:
            m = re.search(r'当前：([^）)]+)', d)
            if m:
                got = m.group(1).strip()
                return got == want, got
    return None, ''


def verify(n):
    """反查真实生效主题：先语义（主题名），失败再退回色值探针打分。"""
    # 1) 语义
    ok, got = verify_by_name(n)
    if ok:
        return True, 'name:%s' % got, []
    # 2) 色值探针（命中该主题令牌的探针点数；要求目标处于第一梯队且 ≥3 点）
    img, vals = canvas_probe()
    score = {}
    for num, sp in pi.SPECS.items():
        s = 0
        for v in vals:
            if any(sp[k] is not None and pi.dmax(v, sp[k]) <= 4
                   for k in ('canvas', 'pane', 'paneAlt', 'card', 'cardAlt', 'soft', 'accent')):
                s += 1
        score[num] = s
    top = sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    best = top[0][0] if top else -1
    ok2 = score.get(n, 0) >= 3 and score.get(n, 0) == score.get(best, 0)
    return ok2, 'color:best=%s top=%s (name=%r)' % (best, top, got), top


def scroll_list(up=True, times=1):
    """在选择器列表区滑动（卡片区 x∈[835,2365]，y∈[560,2000]）。"""
    for _ in range(times):
        if up:
            pi.swipe(1600, 1900, 1600, 700, 260, 0.9)
        else:
            pi.swipe(1600, 700, 1600, 1900, 260, 0.9)


def close_sheet(xml=None):
    xml = xml or pi.dump('pick_close2')
    close = find(xml, '关闭')
    if close:
        pi.tap(close[0]['cx'], close[0]['cy'], 1.2)
        return True
    return False


def set_brightness(dark):
    """官方双变体（21/22）：亮度档必须显式设定 —— 否则 `跟随系统` 下 PiPoG 会渲染成**浅色变体**，
    反查自然命不中深色令牌（2026-10-08 实测：22 连续 3 轮 verify 失败）。"""
    xml = pi.dump('pick_bright')
    want = '深色' if dark else '浅色'
    ns = find(xml, want)
    if ns:
        pi.tap(ns[0]['cx'], ns[0]['cy'], 1.2)
        return True
    # 选中态的分段不是可点节点 ⇒ 用标定坐标兜底（分段控件 x∈[845,1290], y≈458）
    pi.tap(1032 if dark else 900, 458, 1.2)
    return False


def select(n, retries=3):
    for attempt in range(retries + 1):
        xml = open_picker()
        if xml is None:
            log('!! open_picker 失败（attempt %d）' % attempt)
            continue
        found = None
        for sc in range(5):                     # 最多滚 4 屏
            cards = card_nodes(xml)
            log('cards=%d nums=%s' % (len(cards), [c['num'] for c in cards]))
            tgt = [c for c in cards if c['num'] == n]
            if tgt:
                found = tgt[0]
                break
            if not cards:
                pi.shot('pick_nocards.png')
                log('!! 卡片未带编号 desc（截图 pick_nocards.png）')
                break
            scroll_list(up=True, times=1)
            xml = pi.dump('pick_scroll%d' % sc)
        if found is None:
            log('!! 第 %02d 套滚动后仍不可见' % n)
            close_sheet()
            continue
        log('tap card %02d box=%s desc=%r' % (n, found['box'], (found.get('content-desc') or '')[:40]))
        pi.tap(found['cx'], found['cy'], 1.5)
        if n in (21, 22):                       # 官方双变体：显式钉亮度（22=深色 / 21=浅色）
            set_brightness(dark=(n == 22))
        xml2 = pi.dump('pick_after')
        close_sheet(xml2)
        ok, best, img = verify(n)
        log('verify %02d -> hit=%s best=%s' % (n, ok, best))
        if ok:
            return True
        # 失败：滚回顶部再来一轮
    return False


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'open'
    if cmd == 'open':
        xml = open_picker()
        if xml is not None:
            cards = card_nodes(xml)
            log('open: cards=%d' % len(cards))
            for c in cards:
                log('  %02d %s desc=%r' % (c['num'], c['box'], (c.get('content-desc') or '')[:60]))
            pi.shot('pick_sheet.png')
        else:
            log('open: FAILED')
    elif cmd == 'select':
        n = int(sys.argv[2])
        log('=== select %02d ===' % n)
        log('ok=%s' % select(n))
    elif cmd == 'close':
        xml = pi.dump('pick_close')
        close = find(xml, '关闭')
        if close:
            pi.tap(close[0]['cx'], close[0]['cy'], 1.2)
        log('closed')
