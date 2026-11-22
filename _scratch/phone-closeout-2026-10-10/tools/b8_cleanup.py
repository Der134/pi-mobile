"""B8 收尾：撤扩展登记 + 删夹具 + 重启引擎 + 删本轮自检探针会话。

纪律：只删**本轮**产生的探针会话（「连通性自检」且今天）；用户既有会话一律不动。
"""
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import sweep  # noqa: E402

NAV = {'引擎': (180, 2924), '会话': (540, 2924), '聊天': (900, 2924), '设置': (1260, 2924)}
REMOTE_DIR = '/sdcard/Download/pipocket-ext'
L = []


def log(m):
    L.append(str(m))
    ph.log('[b8c] ' + str(m))


def texts(xml):
    return [((n.get('content-desc') or '') + ' | ' + (n.get('text') or '')).strip(' |')
            for n in ph.nodes(xml)]


def unregister_ext():
    sweep.reset_to_home()
    ph.tap(*NAV['设置'], wait=2.0)
    for _ in range(3):
        ph.swipe(720, 1200, 720, 2600, ms=300, wait=0.6)
    row = None
    xml = ''
    for i in range(14):
        xml = ph.dump(f'b8c_ext_{i:02d}')
        hits = [n for n in ph.nodes(xml) if 'uidemo2.ts' in (n.get('text') or '')]
        if hits:
            row = hits[0]
            break
        ph.swipe(720, 2500, 720, 1300, ms=400, wait=0.9)
    if row is None:
        log('扩展登记行未找到（可能已撤）')
        return False
    y1, y2 = row['box'][1], row['box'][3]
    del_btn = [n for n in ph.nodes(xml) if n.get('clickable') == 'true'
               and not (n.get('content-desc') or '') and not (n.get('text') or '')
               and y1 <= n['cy'] <= y2 and n['cx'] > 900]
    log(f'扩展行 y=[{y1},{y2}]；删除键候选 = {[n["box"] for n in del_btn]}')
    if not del_btn:
        log('删除键未找到')
        return False
    ph.tap(del_btn[0]['cx'], del_btn[0]['cy'], wait=1.5)
    xml2 = ph.dump('b8c_ext_after')
    gone = not any('uidemo2.ts' in (n.get('text') or '') for n in ph.nodes(xml2))
    log(f'撤登记后 uidemo2.ts 仍在 = {not gone}')
    return gone


def restart_engine():
    sweep.reset_to_home()
    ph.tap(*NAV['引擎'], wait=2.0)
    xml = ph.dump('b8c_engine')
    btn = [n for n in ph.nodes(xml) if '强制重启' in (n.get('content-desc') or '')]
    if btn:
        ph.tap(btn[0]['cx'], btn[0]['cy'], wait=2.0)
        confirm = [n for n in ph.nodes(ph.dump('b8c_confirm'))
                   if (n.get('content-desc') or '').strip() in ('重启', '确定', '强制重启')]
        if confirm:
            ph.tap(confirm[0]['cx'], confirm[0]['cy'], wait=2.0)
    for _ in range(20):
        time.sleep(2)
        if '运行中' in '\n'.join(texts(ph.dump('b8c_wait'))):
            break
    log('引擎已重启（扩展已撤登记）')


def delete_today_probe_session():
    sweep.reset_to_home()
    ph.tap(*NAV['会话'], wait=2.0)
    xml = ph.dump('b8c_sess')
    card = None
    for n in ph.nodes(xml):
        d = n.get('content-desc') or ''
        if '连通性自检' in d and '今天' in d:
            card = n
            break
    if card is None:
        log('今天的自检探针会话未找到（可能已删）')
        return False
    log(f'探针卡 = {repr((card.get("content-desc") or "")[:60])} box={card["box"]}')
    # 长按卡片（input swipe 同点长按）
    ph.sh('input', 'swipe', card['cx'], card['cy'], card['cx'], card['cy'], 1200)
    time.sleep(1.5)
    xml2 = ph.dump('b8c_menu')
    item = [n for n in ph.nodes(xml2) if '删除会话' in (n.get('content-desc') or '')]
    if not item:
        log('长按菜单「删除会话」未出现')
        return False
    ph.tap(item[0]['cx'], item[0]['cy'], wait=1.5)
    xml3 = ph.dump('b8c_confirm2')
    ok = [n for n in ph.nodes(xml3) if (n.get('content-desc') or '').strip() == '删除']
    if not ok:
        log('删除确认按钮未找到')
        return False
    ph.tap(ok[0]['cx'], ok[0]['cy'], wait=2.0)
    xml4 = ph.dump('b8c_after_del')
    left = [t for t in texts(xml4) if '连通性自检' in t and '今天' in t]
    log(f'删除后今天探针仍在 = {bool(left)}')
    return not left


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('b8c-start')
    log(f'扩展登记已撤 = {unregister_ext()}')
    subprocess.run([ph.ADB, '-s', ph.SERIAL, 'shell', 'rm', '-rf', REMOTE_DIR],
                   capture_output=True, timeout=60)
    log(f'夹具目录已删 {REMOTE_DIR}')
    restart_engine()
    log(f'今天探针会话已删 = {delete_today_probe_session()}')
    out = os.path.join(ph.OUT, 'b8_cleanup.txt')
    try:
        with open(out, 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
    except OSError:
        pass


if __name__ == '__main__':
    main()
