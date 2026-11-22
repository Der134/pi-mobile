"""§7/A11 手机侧冒烟 · 第一组：F1 / F6 / B16 / A9 / F4（逐项 try，互不拖死）。"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

L = []
NAV = {'引擎': (180, 2924), '会话': (540, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}


def log(m):
    L.append(str(m))
    ph.log('[s1] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def has(xml, key):
    return any(key in t for t in texts(xml))


def go(page):
    sweep.reset_to_home()
    ph.tap(*NAV[page], wait=2.0)
    return ph.dump('s1_' + page)


def settings_top():
    for _ in range(9):
        ph.swipe(720, 900, 720, 2600, ms=420, wait=0.5)   # 手指下滑 = 回顶


def settings_find(key, tag, tries=16):
    go('设置')
    settings_top()
    for i in range(tries):
        xml = ph.dump(f'{tag}_{i:02d}')
        if has(xml, key):
            return xml
        ph.swipe(720, 2500, 720, 1300, ms=450, wait=0.9)
    return xml


def hide_ime():
    ph.sh('input', 'keyevent', '111')
    time.sleep(0.8)


def item_f1():
    go('设置')
    settings_top()
    xml = ph.dump('s1_f1_top')
    log('F1 codemode 行 = ' + repr(has(xml, 'codemode')) + ' / tool_search 行 = ' + repr(has(xml, 'tool_search')))
    ph.shot('s1_f1_tools', tag='s1')


def item_f6():
    xml = settings_find('列出已安装', 's1_f6a')
    inst = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '安装']
    log('F6 安装按钮 = ' + repr(bool(inst)))
    if not inst:
        return
    ph.tap(inst[0]['cx'], inst[0]['cy'], wait=1.5)
    dlg = ph.dump('s1_f6_dlg')
    log('F6 对话框标题命中 = ' + repr(has(dlg, '安装扩展 / 技能包')))
    fields = [n for n in ph.nodes(dlg) if (n.get('class') or '').endswith('EditText')]
    log('F6 输入框 = ' + repr(bool(fields)))
    if not fields:
        return
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=0.8)
    ph.sh('input', 'text', './probe/no-install')
    hide_ime()
    dlg2 = ph.dump('s1_f6_filled')
    go_btn = [n for n in ph.nodes(dlg2) if (n.get('content-desc') or '').strip() == '安装']
    log('F6 对话框内安装按钮 = ' + repr(bool(go_btn)))
    if go_btn:
        ph.tap(go_btn[0]['cx'], go_btn[0]['cy'], wait=1.5)
        conf = ph.dump('s1_f6_confirm')
        log('F6 确认框文本 = ' + repr([t for t in texts(conf) if t][:14]))
        ph.shot('s1_f6_confirm', tag='s1')
        can = [n for n in ph.nodes(conf) if '取消' in (n.get('content-desc') or '')]
        if can:
            ph.tap(can[0]['cx'], can[0]['cy'], wait=1.0)
    # 关掉安装对话框
    for _ in range(2):
        xml = ph.dump('s1_f6_close')
        can = [n for n in ph.nodes(xml) if '取消' in (n.get('content-desc') or '')]
        if not can:
            break
        ph.tap(can[0]['cx'], can[0]['cy'], wait=1.0)


def item_b16():
    xml = settings_find('compact 诊断帧', 's1_b16', tries=12)
    label = [n for n in ph.nodes(xml) if 'compact 诊断帧' in (n.get('content-desc') or '')]
    log('B16 开关行 = ' + repr(bool(label)))
    if not label:
        return
    ly = label[0]['cy']
    sw = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
          and abs(n['cy'] - ly) <= 80 and n['cx'] > 900]
    log('B16 开关候选 = ' + repr([n['box'] for n in sw]))
    if not sw:
        return
    before = (sw[0].get('content-desc') or '').strip()
    ph.tap(sw[0]['cx'], sw[0]['cy'], wait=1.2)
    xml2 = ph.dump('s1_b16_after')
    label2 = [n for n in ph.nodes(xml2) if 'compact 诊断帧' in (n.get('content-desc') or '')]
    ly2 = label2[0]['cy'] if label2 else ly
    sw2 = [n for n in ph.nodes(xml2) if n.get('clickable') == 'true'
           and abs(n['cy'] - ly2) <= 80 and n['cx'] > 900]
    after = (sw2[0].get('content-desc') or '').strip() if sw2 else '?'
    log(f'B16 切换 before={before!r} after={after!r}')
    if sw2:
        ph.tap(sw2[0]['cx'], sw2[0]['cy'], wait=1.2)
    log('B16 已还原')


def item_a9():
    xml = go('会话')
    sw = [n for n in ph.nodes(xml) if '工作区' in (n.get('content-desc') or '')
          and n.get('clickable') == 'true']
    log('A9 开关候选 = ' + repr([(n['box'], (n.get('content-desc') or '')[:40]) for n in sw]))
    if not sw:
        return
    target = sw[0]
    before = (target.get('content-desc') or '').replace('\n', '/')
    ph.tap(target['cx'], target['cy'], wait=1.5)
    xml2 = ph.dump('s1_a9_on')
    after = [t for t in texts(xml2) if '工作区' in t][:3]
    log(f'A9 before={before!r} after={after!r}')
    ph.shot('s1_a9_on', tag='s1')
    sw2 = [n for n in ph.nodes(xml2) if '工作区' in (n.get('content-desc') or '')
           and n.get('clickable') == 'true']
    if sw2:
        ph.tap(sw2[0]['cx'], sw2[0]['cy'], wait=1.5)
    log('A9 已还原')


def item_f4():
    xml = settings_find('资源（技能 / 提示模板 / 主题）', 's1_f4', tries=16)
    btn = [n for n in ph.nodes(xml) if '资源（技能 / 提示模板 / 主题）' in (n.get('content-desc') or '')
           and n.get('clickable') == 'true']
    log('F4 资源卡 = ' + repr(bool(btn)))
    if not btn:
        return
    ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
    xml2 = ph.dump('s1_f4_page')
    log('F4 资源页文本 = ' + repr([t for t in texts(xml2) if t][:16]))
    ph.shot('s1_f4_page', tag='s1')
    back = ph.find(xml2, 'Back', clickable=True)
    if back:
        ph.tap(back[0]['cx'], back[0]['cy'], wait=1.2)


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('s1-start')
    for name, fn in (('F1', item_f1), ('F6', item_f6), ('B16', item_b16), ('F4', item_f4)):
        try:
            fn()
            log(f'== {name} done ==')
        except Exception as e:  # noqa: BLE001
            log(f'{name} EXC: {e!r}')
    with open(os.path.join(ph.OUT, 'spots1.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
