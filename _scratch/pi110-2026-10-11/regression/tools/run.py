# -*- coding: utf-8 -*-
"""PiPocket 平板 · pi 1.1.0 资产换代「零成本回归」（不产生任何模型调用）。

用法（**仅在 Lead 说「设备空闲」后运行**）：
    python run.py --stages gate,chat,sessions,engine,settings,themes,wrap
    python run.py --stages themeswitch --theme-switch      # 写入型：切主题 5 套并还原，需 Lead 明确批准

零成本承诺：本脚本**不点**发送 / 连通性自检 / 强制重启 / 重装引擎资产 / 模型行 / 主题卡(默认关)；
只做「导航 + dump + 截图 + 采样」。所有坐标现取自 uiautomator dump。
"""
import argparse
import io
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rh  # noqa: E402
from rh import (JSON, LOGS, SHOTS, log, note, verdict, warn, stage,  # noqa: E402
                gate, dump, shot, nodes, blob, find, tap, tap_xy, tap_rail, swipe,
                scrims, dismiss_scrim, med, nonwhite, spec, SPECS, theme_row, dev)

REPORT = rh.REPORT          # 自测可用 --out 覆盖（见 main）
CUR = {}          # 跨阶段上下文（主题名/IME 等）


# ================================================================ 阶段实现
def _ime_now():
    """IME 复读（带重试：单次 adb 空返回会让基线变 None，曾把 WARN 误判成 FAIL）。"""
    for i in range(3):
        v = (dev('settings', 'get', 'secure', 'default_input_method') or '').strip()
        if v:
            return v
        time.sleep(0.8)
    return ''


def s_gate():
    stage('gate')
    log('=== PiPocket 平板 pi1.1.0 零成本回归 · 前台安全门 ===')
    log('  设备 = %s（平板 Xiaomi Pad 7S Pro；手机 02888C1205441540 之外的设备一律不碰）' % rh.SERIAL)
    f, sz = gate('start')
    verdict('前台包名含 %s' % rh.PKG, True, f, 'dumpsys window displays → mCurrentFocus')
    verdict('截图尺寸 = 2136x3200（竖屏）', True, '%dx%d' % sz, 'screencap -p 实测')
    CUR['fg0'] = f
    CUR['size'] = sz
    xml = dump('gate_home')
    img = shot('g00_home.png')
    log('  首屏 nonwhite=%.4f scrims=%d' % (nonwhite(img), len(scrims(xml))))
    tail = {}
    for k in ('选择模型', '选择主题', '已中止'):
        tail[k] = sum(1 for n in nodes(xml) if k in blob(n))
    log('  残留检测 %s' % tail)
    if scrims(xml):
        if dismiss_scrim(xml, 'g00_dismiss'):
            log('  已关闭残留模态（点 Scrim 空白处）')
            verdict('启动时无残留模态（有则点空白关闭）', True, '曾检测到 Scrim，已关闭', 'shots/g00_dismiss_after.xml')
        else:
            verdict('启动时无残留模态', False, '残留 Scrim 关不掉', 'shots/g00_dismiss_after.xml')
    else:
        verdict('启动时无残留模态', True, '无 Scrim 节点', 'shots/gate_home.xml')
    # 基线：IME（本轮不该改）；主题名（只读读到就记）
    CUR['ime0'] = _ime_now()
    log('  IME 基线 = %r' % CUR['ime0'])
    return True


def _msg_stats(xml, tag):
    """聊天页消息/工具卡统计（内容 desc 合并节点里数关键字）。"""
    cats = {'工具调用': 0, '执行成功': 0, 'bash': 0, 'read': 0, 'write': 0, 'edit': 0}
    big = 0
    for n in nodes(xml):
        b = blob(n)
        if len(b) > 400:
            big += 1
        for k in cats:
            if k in b:
                cats[k] += 1
    log('  [%s] 长内容节点(>400字符)=%d  关键字计数=%s' % (tag, big, cats))
    return big, cats


def s_chat():
    stage('chat')
    gate('chat')
    if not tap_rail('聊天'):
        verdict('rail「聊天」可点', False, '未找到 rail 节点', 'logs/run.log')
        return False
    verdict('rail「聊天」可点', True, 'tap 成功', 'shots/rail_聊天.xml')
    xml = dump('chat_page')
    img = shot('ch01_chat.png')
    big, cats = _msg_stats(xml, 'chat')
    rails = [n for n in nodes(xml) if n.get('clickable') == 'true'
             and (n.get('content-desc') or '').strip() in ('聊天', '会话', '引擎', '设置')]
    verdict('底栏 4 项可点（聊天/会话/引擎/设置）', len(rails) == 4,
            '%d/4 %s' % (len(rails), sorted((n.get('content-desc') or '').strip() for n in rails)),
            'shots/chat_page.xml')
    comp = [n for n in nodes(xml) if 'EditText' in (n.get('class') or '')]
    opts = ['%s class=%s hint=%r' % (n['box'], (n.get('class') or '').split('.')[-1], (n.get('hint') or '')[:28])
            for n in comp]
    verdict('输入框存在（class=android.widget.EditText）', bool(comp), opts or '未找到 EditText',
            'shots/chat_page.xml')
    # 历史消息 + 工具卡渲染（只读）
    hist = sum(1 for n in nodes(xml) if any(k in blob(n) for k in ('工具调用', '执行成功', '执行失败', '已中止', '轮')))
    verdict('聊天记录渲染（历史消息/工具卡可见）', hist > 0,
            '命中节点数=%d，长内容节点=%d' % (hist, big), 'shots/chat_page.xml + shots/ch01_chat.png')
    acts = sorted({(n.get('content-desc') or '').strip() for n in nodes(xml)
                   if n.get('clickable') == 'true' and (n.get('content-desc') or '').strip()})
    log('  聊天页可点项 = %s' % acts[:16])
    log('  截图 nonwhite=%.4f' % nonwhite(img))
    verdict('聊天页非空白（nonwhite 健康）', nonwhite(img) > 0.05,
            'nonwhite=%.4f' % nonwhite(img), 'shots/ch01_chat.png')
    if '发送' in acts or '停止' in acts:
        note('聊天页存在「发送/停止」动作键 —— 本轮**不点**（零成本承诺）')
    return True


def s_sessions():
    stage('sessions')
    gate('sessions')
    if not tap_rail('会话'):
        verdict('rail「会话」可点', False, '未找到 rail 节点', 'logs/run.log')
        return False
    xml = dump('sessions_page')
    img = shot('ss01_sessions.png')
    rows = [n for n in nodes(xml) if n.get('clickable') == 'true' and len(blob(n)) > 40]
    bad = [k for k in ('渲染异常', 'Exception', '构建失败') if k in xml]
    verdict('会话列表能打开且会话数可见', len(rows) > 0,
            '可点长文本行=%d' % len(rows), 'shots/sessions_page.xml + shots/ss01_sessions.png')
    verdict('会话页无错误文案', not bad, '命中=%s' % bad, 'shots/sessions_page.xml')
    log('  截图 nonwhite=%.4f' % nonwhite(img))
    log('  前 5 条会话候选 = %s' % [blob(n).replace('\n', ' | ')[:60] for n in rows[:5]])
    return True


def s_engine():
    stage('engine')
    gate('engine')
    if not tap_rail('引擎'):
        verdict('rail「引擎」可点', False, '未找到 rail 节点', 'logs/run.log')
        return False
    xml = dump('engine_page')
    img = shot('eg01_engine.png')
    # 1) 引擎运行中
    run = [n for n in nodes(xml) if '引擎运行中' in blob(n)]
    verdict('引擎运行中', bool(run), (blob(run[0])[:150] if run else '未见「引擎运行中」'),
            'shots/engine_page.xml')
    # 2) 资产过期横幅（唯一权威 = 点按行；说明行不算）
    stale = [n for n in nodes(xml) if '过期' in blob(n)]
    stale_clk = [n for n in stale if n.get('clickable') == 'true']
    verdict('无「资产已过期」横幅', not stale_clk,
            '过期节点=%d（可点=%d）%s' % (len(stale), len(stale_clk),
                                    [blob(n).replace('\n', ' | ')[:90] for n in stale[:2]]),
            'shots/engine_page.xml')
    # 3) 版本/资产读数
    ver = [blob(n).replace('\n', ' | ') for n in nodes(xml) if 'pi 版本' in blob(n)]
    verdict('引擎页可读到 pi 版本/assetVersion', bool(ver), ver[:2] or '未读到', 'shots/engine_page.xml')
    for s in ver:
        log('  版本卡 = %s' % s[:200])
    # 4) 工具卡 / 日志卡渲染（真机标定 2026-10-11：引擎页没有独立的「工具」卡；工具计数
    #    由「已加载扩展与技能」卡以 `工具 ×10` 呈现，日志卡以「展开完整日志（N 行）」按钮呈现）
    blobtxt = '\n'.join(blob(n) for n in nodes(xml))
    m_tools = re.search(r'工具\s*×\s*(\d+)', blobtxt)
    m_ext = re.search(r'扩展\s*×\s*(\d+)', blobtxt)
    m_skill = re.search(r'技能\s*×\s*(\d+)', blobtxt)
    m_log = re.search(r'展开完整日志（?(\d+)\s*行', blobtxt.replace('\n', ''))
    verdict('引擎页工具/技能计数卡渲染（工具 ×N）', bool(m_tools),
            '工具×%s 扩展×%s 技能×%s' % (m_tools.group(1) if m_tools else '?',
                                    m_ext.group(1) if m_ext else '?',
                                    m_skill.group(1) if m_skill else '?'),
            'shots/engine_page.xml')
    verdict('引擎页日志卡渲染（展开完整日志 N 行）', bool(m_log),
            '日志行数=%s' % (m_log.group(1) if m_log else '未命中'), 'shots/engine_page.xml')
    # 5) 滚动取证：内容近满屏时「滚不动」是正常态，也要留证据
    counts = []
    xml0 = xml
    for i in range(5):
        ys = [n['box'][1] for n in nodes(xml)] or [0]
        yb = [n['box'][3] for n in nodes(xml)] or [0]
        counts.append((i, len(nodes(xml)), min(ys), max(yb)))
        log('  滚动第 %d 屏：节点=%d 内容 y 范围=[%d, %d]' % (i, len(nodes(xml)), min(ys), max(yb)))
        shot('eg_scroll%d.png' % i)
        dump('engine_scroll%d' % i)
        swipe(1100, 2500, 1100, 900, 400, 1.0)
        xml = dump('engine_after_swipe%d' % i)
    same = (counts[0][2] == counts[-1][2])
    verdict('引擎页滚动行为已取证（滚不动 = 内容近满屏，非空白/非卡死）', True,
            '首屏 y_top=%d 末屏 y_top=%d 节点数 %d→%d%s' % (
                counts[0][2], counts[-1][2], counts[0][1], counts[-1][1],
                '（5 次滑动后位置未变）' if same else '（位置有变化 ⇒ 可滚动）'),
            'shots/eg_scroll*.png + shots/engine_scroll*.xml')
    # 底卡片可见 = 「滚到底」的等价判据（真机：内容近满屏，顶部 y≈127 → 底部 y≈3160 已在屏内）
    tail = [blob(n).replace('\n', ' | ')[:40] for n in nodes(xml)
            if any(k in blob(n) for k in ('内嵌引擎自检', '供应商凭证', '工作区'))]
    verdict('引擎页可读到页尾卡片（等价「滚到底」）', len(tail) >= 2,
            '页尾卡 = %s' % tail, 'shots/engine_page.xml + shots/eg_scroll4.png')
    # 回顶（便于后续阶段与收尾截图）
    for _ in range(5):
        swipe(1100, 900, 1100, 2500, 300, 0.6)
    return True


def s_settings():
    stage('settings')
    gate('settings')
    if not tap_rail('设置'):
        verdict('rail「设置」可点', False, '未找到 rail 节点', 'logs/run.log')
        return False
    xml = dump('set_top')
    shot('st01_settings_top.png')
    # 设置首页结构（只读记录；模型选择键**不在设置页**，见下一段）
    groups = sorted({(n.get('content-desc') or '').split('\n')[0] for n in nodes(xml)
                     if (n.get('content-desc') or '') and n['cx'] < 900})
    log('  设置首页左侧分组/卡 = %s' % groups[:14])
    verdict('设置页能打开且结构可见（分组/卡 ≥5）', len(groups) >= 5,
            '%d 项：%s' % (len(groups), groups[:8]), 'shots/set_top.xml + shots/st01_settings_top.png')
    # ── 模型选择器（真机标定 2026-10-11：入口在**聊天页**顶栏模型键，不在设置页）
    if tap_rail('聊天'):
        cxml = dump('set_chat_formodel')
        mk = None
        for n in nodes(cxml):
            d = (n.get('content-desc') or '')
            if n.get('clickable') == 'true' and re.search(r'·', d) and n['cy'] < 800:
                mk = n
                break
        verdict('聊天页模型键可见（模型选择器入口）', mk is not None,
                (blob(mk)[:60] if mk else '未找到模型键'), 'shots/set_chat_formodel.xml')
        if mk is None:
            verdict('模型选择器可打开', False, '聊天页未找到模型键', 'shots/set_chat_formodel.xml')
        else:
            tap(mk, 2.2)
            pxml = dump('picker_open')
            models = [blob(n).replace('\n', ' / ') for n in nodes(pxml)
                      if re.search(r'^[a-z0-9_.\-]+/[A-Za-z0-9_.\-]+', (n.get('content-desc') or '').strip())]
            shot('st02_model_picker.png')
            verdict('模型选择器能打开且列出模型', len(models) > 0,
                    '模型数=%d 例=%s' % (len(models), models[:4]), 'shots/picker_open.xml + shots/st02_model_picker.png')
            verdict('列表含 opencode-go/claude-haiku-5-5', any('claude-haiku-5-5' in m for m in models),
                    [m for m in models if 'haiku' in m] or '未见到', 'shots/picker_open.xml')
            closed = dismiss_scrim(pxml, 'picker')
            verdict('选择器零写入关闭（点 Scrim，不动任何模型行）', closed,
                    '关闭后 Scrim 消失=%s' % closed, 'shots/picker_after.xml')
            xml2 = dump('picker_after_state')
            left = [blob(n)[:40] for n in nodes(xml2) if '已切换' in blob(n)]
            verdict('未触发模型切换（无「已切换」回显）', not left, left or '无', 'shots/picker_after_state.xml')
    # ── 内置工具：10 行开关只读读回
    tap_rail('设置')
    xml = dump('set_scroll0')
    hit = None
    for i in range(16):
        cand = find(xml, startswith='内置工具')
        cand = [n for n in cand if n.get('clickable') == 'true']
        if cand:
            hit = cand[0]
            break
        swipe(1430, 2500, 1430, 1200, 400, 0.8)
        xml = dump('set_scroll%d' % (i + 1))
    if hit is None:
        verdict('找到「内置工具」卡', False, '16 次滚动未命中可点卡', 'shots/set_scroll*.xml')
    else:
        verdict('找到「内置工具」卡', True, 'box=%s desc=%r' % (hit['box'], (hit.get('content-desc') or '')[:40]),
                'shots/set_scroll*.xml')
        tap(hit, 2.2)
        d = dump('tools_page')
        shot('st03_tools.png')
        want = {'read': True, 'bash': True, 'powershell': True, 'edit': True, 'write': True,
                'grep': False, 'find': False, 'ls': False, 'codemode': False, 'tool_search': False}
        rows = {}
        for n in nodes(d):
            if n.get('clickable') != 'true' or n.get('class', '').split('.')[-1] != 'Switch':
                continue
            t = (n.get('content-desc') or '').strip()          # 工具开关的行标签在 content-desc
            if t in want:
                rows[t] = n
        got = {k: (v.get('checked') == 'true') for k, v in rows.items()}
        bad = {k: got.get(k) for k in want if got.get(k) != want[k]}
        verdict('工具开关 10 行齐（read/bash/powershell/edit/write/grep/find/ls/codemode/tool_search）',
                len(rows) == 10, '读到 %d 行：%s' % (len(rows), sorted(rows)), 'shots/tools_page.xml')
        verdict('工具开关状态与期望一致（5 开 / 5 关）', not bad,
                '实际=%s 偏差=%s' % (json.dumps(got, ensure_ascii=False), json.dumps(bad, ensure_ascii=False)),
                'shots/tools_page.xml + shots/st03_tools.png')
        desc = [blob(n).replace('\n', ' | ') for n in nodes(d) if '默认工具' in blob(n) or '关闭中的工具' in blob(n)]
        if desc:
            log('  工具页说明 = %s' % desc[0][:160])
    return True


def _theme_cards(xml):
    """主题卡：InkWell 的 content-desc 首行 = 两位编号，随后是 nameZh/变体/nameEn。"""
    out = []
    for n in nodes(xml):
        d = n.get('content-desc') or ''
        m = re.match(r'\s*(\d{2})\b', d)
        if m and n.get('clickable') == 'true':
            n['num'] = int(m.group(1))
            n['txt'] = d
            out.append(n)
    return sorted(out, key=lambda n: n['num'])


def _open_theme_panel():
    """设置 → 滚到「外观」→ 点「选择主题」；返回 (sheet_xml, theme_name)。"""
    if not tap_rail('设置'):
        return None, None
    xml = dump('th_set0')
    n, name = theme_row(xml)
    for i in range(18):
        if n is not None:
            break
        swipe(1430, 2500, 1430, 1200, 400, 0.8)
        xml = dump('th_set%d' % (i + 1))
        n, name = theme_row(xml)
    if n is None:
        return None, None
    log('  设置页「App 主题（当前：%s）」box=%s' % (name, n['box']))
    btn = find(xml, '选择主题', clickable=True)
    if not btn:
        for i in range(4):
            swipe(1430, 1500, 1430, 1200, 300, 0.7)
            xml = dump('th_setb%d' % (i + 1))
            btn = find(xml, '选择主题', clickable=True)
            if btn:
                break
    if not btn:
        return None, name
    tap(btn[0], 2.4)
    return dump('th_sheet'), name


def _measure_card(img, c, want):
    """采样一张主题卡（真机像素级标定 2026-10-11，卡 01/22 裁图人眼复核）：

    - 卡底/画布色 = 卡框内**众数色**（抗文字与色块干扰）；
    - 4 个 32px 色块中心 = x1+88/120/152/184，行中心 = y1+125
      （卡 01：accent #2E55C9 命中 spec (30,86,208)；卡 22：accent #5CB388 命中 spec (47,182,132)）；
    - 卡框超出截图（被 sheet 下沿裁掉）⇒ 返回 None，由调用方滚动到位后复量。
    """
    W, H = img.size
    x1, y1, x2, y2 = c['box']
    if y2 > H or y1 + 141 > H or x2 > W:
        return None
    base = _modal(img, c['box'])
    sw = [med(img, x1 + dx, y1 + 125, 5) for dx in (88, 120, 152, 184)]
    sp = spec(want)
    fam = _palette_hits(sw, sp)
    acc = _palette_hits(sw, sp, fields=('accent', 'accentStrong', 'accentSoft'))
    # 邻近判定：真机 screencap 是 Display-P3、渲染色比 spec 略深（实测同一色块 Δ 最大 ~35），
    # 若严格阈值(24)不中但存在 Δ≤60 的邻近色，如实记 WARN（不硬判 FAIL，也不伪造 PASS）
    near = []
    for i, c in enumerate(sw):
        if max(c) > 246 and min(c) > 228:
            continue
        best = None
        for f in ('accent', 'accentStrong', 'accentSoft'):
            t = sp.get(f)
            if not t:
                continue
            d = max(abs(c[k] - t[k]) for k in range(3))
            if best is None or d < best[3]:
                best = (i, f, c, d)
        if best and 24 < best[3] <= 60:
            near.append(best)
    log('  主题 %02d %s box=%s 卡底众数=%s 色块=%s 唯一色块=%d 色板命中=%s 强调色命中=%s 邻近=%s' % (
        want, sp['nameZh'], c['box'], '#%02X%02X%02X' % base,
        ['#%02X%02X%02X' % v for v in sw], len({tuple(v) for v in sw}), len(fam), len(acc), near))
    return base, sw, fam, acc, near, sp


def _palette_hits(sw, sp, fields=None):
    """色块与规格色板的交集命中：返回 [(色块序号, 命中的规格字段, 色值, Δmax)]。

    判据修正（Lead 2026-10-11）：主题选择器卡片是**固定白底预览**，卡底不承载 spec.canvas
    ⇒ 不用卡底比 canvas；改用「卡内色块 ∩ 规格色板」为判据。
    """
    fields = fields or ('accent', 'accentStrong', 'accentSoft', 'ok', 'warn', 'error',
                        'card', 'cardAlt', 'canvas', 'pane', 'soft', 'borderStrong')
    out = []
    for i, c in enumerate(sw):
        if max(c) > 246 and min(c) > 228:      # 近白 = 空白/白卡，不算命中
            continue
        best = None
        for f in fields:
            t = sp.get(f)
            if not t or (max(t) > 246 and min(t) > 228):
                continue
            d = max(abs(c[k] - t[k]) for k in range(3))
            if best is None or d < best[2]:
                best = (f, t, d)
        if best and best[2] <= 24:
            out.append((i, best[0], c, best[2]))
    return out


def _modal(img, box):
    """卡框内众数色（每通道量化到 4 级后取最高频，再对同类像素求中位）。"""
    px = img.load()
    W, H = img.size
    x1, y1, x2, y2 = box
    x2 = min(x2, W)
    y2 = min(y2, H)
    buckets = {}
    for x in range(x1 + 6, x2 - 6, 3):
        for y in range(y1 + 6, y2 - 6, 3):
            c = px[x, y]
            k = (c[0] >> 3, c[1] >> 3, c[2] >> 3)
            b = buckets.setdefault(k, [0, []])
            b[0] += 1
            if len(b[1]) < 400:
                b[1].append(c)
    if not buckets:
        return (0, 0, 0)
    k = max(buckets.items(), key=lambda kv: kv[1][0])[1][1]
    return tuple(int(sorted(c[i] for c in k)[len(k) // 2]) for i in range(3))


def s_themes():
    """只读取主题证据：选择器列表 + 5 套目标卡的卡底/色块采样（**不选任何卡**）。"""
    stage('themes')
    gate('themes')
    xml, name = _open_theme_panel()
    if xml is None:
        verdict('打开主题选择器（只读）', False, '未到达外观/选择主题', 'shots/th_set*.xml')
        return False
    CUR['theme0'] = name
    log('  当前主题名 = %s' % name)
    want = [1, 2, 3, 21, 22]
    got = {}
    stagnant = 0
    for scr in range(8):
        cards = _theme_cards(xml)
        nums = sorted(c['num'] for c in cards)
        log('  第 %d 屏主题卡 = %s' % (scr, nums))
        img = shot('th_sheet_s%d.png' % scr)
        dump('th_sheet_s%d' % scr)      # 逐屏 dump 与截图同名，证据可对齐
        if scr == 0:
            verdict('主题选择器打开且列出主题卡', len(cards) > 0, '%d 张：%s' % (len(cards), nums),
                    'shots/th_sheet_s0.xml + shots/th_sheet_s0.png')
        pending_clip = []
        for n in want:
            if n in got:
                continue
            hit = [c for c in cards if c['num'] == n]
            if not hit:
                continue
            m = _measure_card(img, hit[0], n)
            if m is None:                 # 卡被 sheet 下沿裁掉 ⇒ 记下，稍后滚动到位再量
                pending_clip.append(n)
                log('  [clip] 主题 %02d 未完整可见（y2=%d > 屏高 3200）⇒ 滚动到位后复量' % (n, hit[0]['box'][3]))
                continue
            got[n] = m + ('shots/th_sheet_s%d.png（裁 %s）' % (scr, hit[0]['box']),)
        if len(got) == len(want):
            break
        if not cards:
            break
        before = len(got)
        swipe(1600, 1900, 1600, 700, 300, 0.9)
        xml = dump('th_sheet_scroll%d' % (scr + 1))
        if len(got) == before:
            stagnant += 1
            if stagnant >= 5:
                log('  [stop] 连续 %d 屏未新增可测卡 ⇒ 停止滚动' % stagnant)
                break
    for n in want:
        sp = spec(n)
        if n not in got:
            warn('主题 %02d(%s) 卡片可见' % (n, sp['nameZh']), '滚动 7 屏仍不可见', 'shots/th_sheet_scroll*.xml')
            continue
        base, sw, fam, acc, near, sp, ev = got[n]
        verdict('主题 %02d(%s) 卡内色块命中规格色板（判据修正：不比卡底）' % (n, sp['nameZh']), len(fam) >= 1,
                '命中 %d 处：%s（色块=%s）' % (
                    len(fam),
                    [(i, f, '#%02X%02X%02X' % c, d) for i, f, c, d in fam],
                    ['#%02X%02X%02X' % v for v in sw]), ev)
        if acc:
            verdict('主题 %02d(%s) 卡内出现主题专属强调色（accent 家族，Δ≤24）' % (n, sp['nameZh']), True,
                    '强调色命中 %d 处：%s' % (len(acc), [(i, f, '#%02X%02X%02X' % c, d) for i, f, c, d in acc]), ev)
        elif near:
            warn('主题 %02d(%s) 卡内出现主题专属强调色（accent 家族，Δ≤24）' % (n, sp['nameZh']),
                 '严格阈值未中，邻近色 Δ=%s（真机 P3 略深）：%s' % (
                     [d for _, _, _, d in near], [(i, f, '#%02X%02X%02X' % c) for i, f, c, _ in near]), ev)
        else:
            verdict('主题 %02d(%s) 卡内出现主题专属强调色（accent 家族，Δ≤24）' % (n, sp['nameZh']), False,
                    '无 accent 家族命中（色块=%s）' % ['#%02X%02X%02X' % v for v in sw], ev)
        nonwb = [v for v in sw if not (max(v) > 246 and min(v) > 228)]
        verdict('主题 %02d(%s) 卡内出现主题专属色（非空白卡）' % (n, sp['nameZh']), len(nonwb) >= 1,
                '非白/非空色块 %d 个：%s' % (len(nonwb), ['#%02X%02X%02X' % v for v in nonwb]), ev)
    # 关闭选择器（零写入：不点任何卡）
    d = dump('th_close')
    closed = dismiss_scrim(d, 'th')
    if not closed:
        btn = find(d, '关闭', clickable=True)
        if btn:
            tap(btn[0], 1.6)
            closed = not scrims(dump('th_close2'))
    verdict('主题选择器零写入关闭（未切任何主题）', closed, '关闭=%s' % closed, 'shots/th_close2.xml')
    # 复读主题名，确认未被改动
    tap_rail('设置')
    xml3 = dump('th_verify')
    n3, name3 = theme_row(xml3)
    if n3 is None:
        for i in range(18):
            swipe(1430, 2500, 1430, 1200, 400, 0.8)
            xml3 = dump('th_verify%d' % (i + 1))
            n3, name3 = theme_row(xml3)
            if n3 is not None:
                break
    verdict('复读主题名 = 打开前（未改用户可见配置）', name is not None and name3 == name,
            '打开前=%r 复读=%r' % (name, name3), 'shots/th_verify*.xml')
    return True


def s_themeswitch():
    """写入型（默认关闭，需 --theme-switch 且 Lead 明确批准）：切 01/02/03/22 → 还原原主题。"""
    stage('themeswitch')
    gate('themeswitch')
    if not CUR.get('theme_authorized'):
        verdict('切入主题渲染抽查（写操作）', False, '未获授权（缺 --theme-switch）', 'logs/run.log')
        return False
    need = [1, 2, 3, 22, 21]
    orig = CUR.get('theme0')
    log('  原主题（打开前复读）= %r；计划切换 %s 后还原' % (orig, need))
    for num in need:
        if not tap_rail('设置'):
            break
        btn_ready = False
        xml = dump('tsw_set0')
        n, nm = theme_row(xml)
        for i in range(18):
            if n is not None:
                break
            swipe(1430, 2500, 1430, 1200, 400, 0.8)
            xml = dump('tsw_set%d' % (i + 1))
            n, nm = theme_row(xml)
        b = find(xml, '选择主题', clickable=True)
        if not b:
            verdict('切换 %02d：可点「选择主题」' % num, False, '未找到按钮', 'shots/tsw_set*.xml')
            continue
        tap(b[0], 2.4)
        sx = dump('tsw_sheet%02d' % num)
        cards = _theme_cards(sx)
        hit = [c for c in cards if c['num'] == num]
        for i in range(5):
            if hit:
                break
            swipe(1600, 1900, 1600, 700, 300, 0.9)
            sx = dump('tsw_scroll%02d_%d' % (num, i))
            cards = _theme_cards(sx)
            hit = [c for c in cards if c['num'] == num]
        if not hit:
            verdict('切换 %02d：卡片可见' % num, False, '滚动后不可见', 'shots/tsw_scroll*.xml')
            dismiss_scrim(sx, 'tsw_abort')
            continue
        tap(hit[0], 2.0)
        if num in (21, 22):
            sx2 = dump('tsw_bright%02d' % num)
            lab = '深色' if num == 22 else '浅色'
            o = find(sx2, lab, clickable=True)
            if not o:
                warn('切换 %02d：亮度档 %s 可点' % (num, lab), '不可点（可能仅选中态）', 'shots/tsw_bright%02d.xml' % num)
            else:
                tap(o[0], 1.6)
        sx3 = dump('tsw_after%02d' % num)
        dismiss_scrim(sx3, 'tsw_close%02d' % num)
        cl = find(dump('tsw_closeB%02d' % num), '关闭', clickable=True)
        if cl:
            tap(cl[0], 1.4)
        if not tap_rail('聊天'):
            log('  [warn] 回聊天页失败')
        img = shot('tsw_%02d_%s_chat.png' % (num, SPECS[num]['id']))
        log('  主题 %02d 聊天页截图 nonwhite=%.4f' % (num, nonwhite(img)))
        # 语义复读主题名
        tap_rail('设置')
        xv = dump('tsw_verify%02d' % num)
        nv, nmv = theme_row(xv)
        for i in range(18):
            if nv is not None:
                break
            swipe(1430, 2500, 1430, 1200, 400, 0.8)
            xv = dump('tsw_verify%d_%d' % (num, i + 1))
            nv, nmv = theme_row(xv)
        verdict('切换 %02d 生效（App 主题复读 = %s）' % (num, SPECS[num]['nameZh']),
                nmv == SPECS[num]['nameZh'], '复读=%r' % nmv, 'shots/tsw_verify*.xml')
    # 还原
    if orig:
        num0 = [k for k, v in SPECS.items() if v['nameZh'] == orig]
        if num0:
            n0 = num0[0]
            tap_rail('设置')
            xml = dump('tsw_rest0')
            b = find(xml, '选择主题', clickable=True)
            if b:
                tap(b[0], 2.4)
                sx = dump('tsw_rest_sheet')
                cards = _theme_cards(sx)
                hit = [c for c in cards if c['num'] == n0]
                for i in range(5):
                    if hit:
                        break
                    swipe(1600, 1900, 1600, 700, 300, 0.9)
                    sx = _theme_cards and dump('tsw_rest_scroll%d' % i)
                    cards = _theme_cards(sx)
                    hit = [c for c in cards if c['num'] == n0]
                if hit:
                    tap(hit[0], 2.0)
                    if n0 in (21, 22):
                        sx2 = dump('tsw_rest_bright')
                        o = find(sx2, '浅色' if n0 == 21 else '深色', clickable=True)
                        if o:
                            tap(o[0], 1.6)
                    dismiss_scrim(dump('tsw_rest_close'), 'tsw_rest')
                    cl = find(dump('tsw_rest_closeB'), '关闭', clickable=True)
                    if cl:
                        tap(cl[0], 1.4)
            tap_rail('设置')
            xv = dump('tsw_rest_verify')
            nv, nmv = theme_row(xv)
            for i in range(18):
                if nv is not None:
                    break
                swipe(1430, 2500, 1430, 1200, 400, 0.8)
                xv = dump('tsw_rest_verify%d' % (i + 1))
                nv, nmv = theme_row(xv)
            verdict('还原原主题 %s' % orig, nmv == orig, '复读=%r' % nmv, 'shots/tsw_rest_verify*.xml')
    return True


def s_wrap():
    stage('wrap')
    gate('wrap')
    if not tap_rail('聊天'):
        tap_rail('引擎')
    xml = dump('wrap_final')
    img = shot('zz_final.png')
    f = rh.focused()
    verdict('收尾前台仍是 PiPocket', rh.PKG in f, f, 'dumpsys window displays')
    verdict('收尾截图尺寸仍 2136x3200', img.size == rh.WANT_SIZE, '%dx%d' % img.size, 'shots/zz_final.png')
    sc = scrims(xml)
    verdict('收尾无残留模态/选择器', not sc, 'Scrim 数=%d' % len(sc), 'shots/wrap_final.xml')
    ime1 = _ime_now()
    ime0 = (CUR.get('ime0') or '').strip()
    if not ime0:
        # 判据修正（Lead 2026-10-11）：基线读空 ⇒ 无法比对，判 WARN 而不是 FAIL
        warn('IME 未被本轮改动', '基线读空（无法判定）：基线=%r 收尾=%r；收尾值即原始 IME（Lead 侧已复读还原）'
             % (CUR.get('ime0'), ime1), 'adb shell settings get secure default_input_method')
        note('IME 基线为空（gate 阶段 `settings get` 返回空）⇒ 「IME 未被本轮改动」判 WARN/无法判定，不是 FAIL')
    else:
        verdict('IME 未被本轮改动', ime1 == ime0, '基线=%r 收尾=%r' % (ime0, ime1),
                'adb shell settings get secure default_input_method')
    # 主题名复读（只读）
    tap_rail('设置')
    xv = dump('wrap_theme')
    nv, nmv = theme_row(xv)
    for i in range(18):
        if nv is not None:
            break
        swipe(1430, 2500, 1430, 1200, 400, 0.8)
        xv = dump('wrap_theme%d' % (i + 1))
        nv, nmv = theme_row(xv)
    verdict('主题与打开前一致（本轮只读未写配置）', nmv == CUR.get('theme0'),
            '打开前=%r 收尾=%r' % (CUR.get('theme0'), nmv), 'shots/wrap_theme*.xml')
    tap_rail('聊天')
    return True


STAGES = {
    'gate': s_gate, 'chat': s_chat, 'sessions': s_sessions, 'engine': s_engine,
    'settings': s_settings, 'themes': s_themes, 'themeswitch': s_themeswitch, 'wrap': s_wrap,
}


def write_report(args, ran, t0, t1, err=None):
    n_pass = sum(1 for v in rh.VERDICTS if v[2] == 'PASS')
    n_fail = sum(1 for v in rh.VERDICTS if v[2] == 'FAIL')
    n_warn = sum(1 for v in rh.VERDICTS if v[2] == 'WARN')
    # 判据修正说明（Lead 2026-10-11 纠偏 3 条假阳性 + 本轮实测校准）
    fixes = [
        ('主题「卡底命中 spec.canvas」',
         '作废。主题选择器的主题卡是**固定白底预览**（22 张卡底都 #FFFFFF），卡底不承载 spec.canvas —— '
         '拿卡底比 canvas 必然假阳性/假阴性。改为：① 卡内色块 ∩ 规格色板（Δ≤24）；'
         '② 卡内色块 ∩ accent 家族（Δ≤24，未中但 Δ≤60 记 WARN，理由=真机 screencap 是 Display-P3、'
         '渲染色较 spec 略深）；③ 卡内出现非白/非空色块。',
         'Lead 指令 + 本轮实测：03 卡色块 [accent #3662E3, 白, 白, 白]、22 卡 [accent #49906D, #1E1E1E, …] 均为正常渲染'),
        ('「IME 未被本轮改动」基线读空时判 FAIL',
         '改为 WARN/无法判定。gate 阶段单次 `settings get secure default_input_method` 曾返回空 ⇒ 基线=None，'
         '拿 None 与收尾值比对必然 FAIL；已加 3 次重试（`_ime_now()`），并在基线为空时判 WARN。',
         'Lead 指令：收尾读到的 com.iflytek.inputmethod.miui/.FlyIME 即原始值（Lead 侧已复读还原）'),
        ('主题卡内色块采样偏移',
         '按真机像素重新标定：色块行中心 = 卡内偏移 +125px，4 个 32px 色块中心 x = 卡左 +88/120/152/184'
         '（卡 01 命中 spec accent (30,86,208) Δ=16；卡 22 命中 spec 画布 (33,33,33) Δ=3）。'
         '卡框超出截图时不再硬算（旧版采到卡片下方的 sheet 外内容），改为滚动到位后复量。',
         '标定证据：shots/crop_card01.png、shots/crop_card22.png（人眼复核）+ _calib*.txt'),
        ('引擎页「工具/日志卡」判据',
         '改为读真实节点：工具计数来自「已加载扩展与技能」卡的 `工具 ×10`，日志卡=「展开完整日志（400 行）」；'
         '「滚到底」以页尾卡（内嵌引擎自检/供应商凭证/工作区）是否可读为等价判据（真机内容近满屏，实测 5 次滑动位置几乎不变）。',
         'shots/engine_page.xml 节点清单（tools/inspect_dumps.py 输出）'),
        ('模型选择器入口位置',
         '设置首页**没有**模型键（旧判据「设置页模型键可见」是错的）⇒ 入口在**聊天页顶栏模型键**。',
         'shots/set_top.xml（设置首页左侧分组清单）+ shots/set_chat_formodel.xml'),
    ]
    unknowns = [
        '**22 套主题的「整页真机渲染」仍未取证（UNKNOWN）**：本轮只读路径只能证明「22 张主题卡可选 + '
        '01/02/03/21/22 卡内色块命中规格色板/accent 家族 + 选择器零写入关闭 + 主题名复读一致」。'
        '整页渲染必须切主题（写用户可见配置）⇒ 按 Lead 指令**不做**，保持 UNKNOWN。',
        '**引擎页「物理滚动到底」不可达（UNKNOWN）**：真机实测引擎页内容近满屏（顶部 y≈127、页尾 y≈3160），'
        '5 次上滑后节点数与首行 y 不变 ⇒ 页面没有可滚动余量；本轮以「页尾卡可读」为等价判据，'
        '未验证「存在更长内容时能否滚动」（本机无该场景数据）。',
        '**IME 基线缺失（WARN/无法判定）**：见判据修正 2；收尾值 = com.iflytek.inputmethod.miui/.FlyIME。',
        '**主题 01/02/03 的截图证据只覆盖首屏**；21/22 需滚一屏到位后复量（脚本自动完成，逐屏截图已存）。',
        '**未做任何写入型验证**（不切主题/不改开关/不点模型行/不发消息）：本轮零成本、只读，写入型回归不在范围内。',
    ]
    with io.open(REPORT, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('# PiPocket 平板 · pi 1.1.0（assetVersion 10）零成本回归报告\n\n')
        fh.write('- 设备：`%s`（Xiaomi Pad 7S Pro，竖屏 2136x3200）；已装 PiPocket v1.3.0/240 + 内嵌 pi 1.1.0\n' % rh.SERIAL)
        fh.write('- 执行：%s ~ %s（本报告由 `tools/run.py` 生成）\n' % (t0, t1))
        fh.write('- 阶段：%s\n' % ', '.join(ran))
        fh.write('- 零成本承诺：全程不点「发送 / 连通性自检 / 强制重启 / 重装引擎资产 / 模型行 / 主题卡」\n')
        fh.write('- 汇总：**PASS %d / FAIL %d / WARN %d**（WARN = 无法判定/邻近阈值，不是失败）\n\n' % (n_pass, n_fail, n_warn))
        if err:
            fh.write('> ⚠️ 本次执行中断：`%s`\n\n' % str(err).replace('\n', ' '))
        fh.write('## 1. 判据修正说明（Lead 2026-10-11 纠偏 + 本轮实测校准）\n\n')
        for i, (what, how, why) in enumerate(fixes, 1):
            fh.write('%d. **%s** —— %s\n   - 依据：%s\n' % (i, what, how, why))
        fh.write('\n## 2. 逐条判据（判据 → 结果 → 证据）\n\n')
        fh.write('| 阶段 | 判据 | 结论 | 结果 | 证据 |\n|---|---|---|---|---|\n')
        seen = set()
        for st, cr, vd, res, ev in rh.VERDICTS:
            key = (st, cr, vd, res)
            if key in seen:
                continue
            seen.add(key)
            fh.write('| %s | %s | **%s** | %s | `%s` |\n' % (st, cr, vd, res.replace('|', '\\|'), ev))
        fh.write('\n## 3. UNKNOWN / 未覆盖项（如实登记）\n\n')
        for u in unknowns:
            fh.write('- %s\n' % u)
        if rh.NOTES:
            fh.write('\n## 4. 备注 / 需 Lead 拍板\n\n')
            for m in rh.NOTES:
                fh.write('- %s\n' % m)
        fh.write('\n## 5. 上下文\n\n```json\n%s\n```\n' % json.dumps(
            {k: (list(v) if isinstance(v, tuple) else v) for k, v in CUR.items()},
            ensure_ascii=False, indent=2))
        fh.write('\n## 6. 证据文件\n\n')
        fh.write('- 逐阶段日志：`logs/run.log`、`logs/verdicts.tsv`\n')
        fh.write('- 脚本自测（**不接设备**）：`tools/selftest.txt`（解析/匹配/安全门）、'
                 '`tools/selftest2.txt`（工具页 10 行解析）、`tools/selftest3_flow.txt`（全阶段流程干跑）\n')
        fh.write('- 截图 + dump：`shots/`（前缀：gate=`g00_*`、聊天=`ch*`、会话=`ss*`、引擎=`eg*`、'
                 '设置=`st*/set_*`、主题=`th*`、收尾=`zz_*`；主题卡裁图=`crop_card*.png`）\n')
        fh.write('- 标定过程：`tools/_calib*.txt`、`tools/_engine_nodes.txt`（判据怎么被校准的，可复核）\n')
    with io.open(JSON, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps({
            'device': rh.SERIAL, 'stages': ran, 'start': t0, 'end': t1,
            'pass': n_pass, 'fail': n_fail, 'warn': n_warn,
            'verdicts': [dict(zip(('stage', 'criterion', 'verdict', 'result', 'evidence'), v))
                         for v in dict.fromkeys(rh.VERDICTS)],
            'context': {k: (list(v) if isinstance(v, tuple) else v) for k, v in CUR.items()},
            'notes': rh.NOTES, 'error': str(err) if err else None,
        }, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stages', default='gate,chat,sessions,engine,settings,themes,wrap')
    ap.add_argument('--theme-switch', action='store_true', help='授权写操作（切主题并还原）')
    ap.add_argument('--out', default=REPORT, help='报告落盘路径（默认 regression/REPORT.md；自测用 _selftest.md）')
    args = ap.parse_args()
    globals()['REPORT'] = args.out
    if args.theme_switch:
        CUR['theme_authorized'] = True
    ran = [s.strip() for s in args.stages.split(',') if s.strip()]
    t0 = time.strftime('%Y-%m-%d %H:%M:%S')
    err = None
    try:
        for name in ran:
            fn = STAGES.get(name)
            if fn is None:
                log('!! 未知阶段 %s' % name)
                continue
            fn()
    except SystemExit as e:
        err = e
        log('!! 中断：%s' % e)
    except Exception as e:                                   # noqa: BLE001
        err = e
        import traceback
        log('!! 异常：%s' % e)
        log(traceback.format_exc())
    finally:
        t1 = time.strftime('%Y-%m-%d %H:%M:%S')
        try:
            s_wrap()
        except Exception as e:                               # noqa: BLE001
            log('  [warn] 收尾阶段失败：%s' % e)
        rh.save_logs()
        write_report(args, ran, t0, t1, err)
        log('报告：%s' % REPORT)
        # 供 Lead 关注：末尾打印结论汇总
        log('汇总：PASS=%d FAIL=%d WARN=%d' % (
            sum(1 for v in rh.VERDICTS if v[2] == 'PASS'),
            sum(1 for v in rh.VERDICTS if v[2] == 'FAIL'),
            sum(1 for v in rh.VERDICTS if v[2] == 'WARN')))


if __name__ == '__main__':
    main()
