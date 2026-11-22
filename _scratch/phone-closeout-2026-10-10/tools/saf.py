"""A8 手机侧：SAF 目录导入 E2E（免「所有文件访问」）。

流程：聊天页/设置页 → 工作区选择器 → 「免授权：导入系统目录」→ 系统目录选择器（DocumentsUI）
      → 选一个目录 → 原生递归拷贝 → 工作区切到 <appExternal>/imported/<名>/ → 引擎可读写。

本机（ColorOS）系统选择器若不可节点式自动化，则如实记录并保留人工 30 秒路径（与平板同口径）。
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[saf] ' + str(m))


def open_picker():
    """从聊天页页头打开工作区选择器（页头第一行有路径/工作区入口）。"""
    ph.sh('am', 'start', '-n', ph.ACT)
    time.sleep(3)
    xml = ph.dump('saf_chat')
    hits = [n for n in ph.nodes(xml) if '工作区' in (n.get('content-desc') or '')
            and n.get('clickable') == 'true']
    if not hits:
        hits = [n for n in ph.nodes(xml) if 'pi agent' in (n.get('content-desc') or '')
                and n.get('clickable') == 'true']
    if not hits:
        raise SystemExit('SAF-FAIL: 页头工作区入口未找到')
    ph.tap(hits[0]['cx'], hits[0]['cy'], wait=2.0)
    return ph.dump('saf_picker')


def main():
    ph.keep_awake(True)
    ph.rotate('portrait')
    ph.assert_foreground('saf-start')
    xml = open_picker()
    log(f'工作区选择器标题命中 = {bool(ph.find(xml, "工作区"))}')
    img = ph.shot('saf_01_picker', tag='saf')
    log(f'选择器截图 {img.size} nonwhite={ph.nonwhite(img)}')

    btn = [n for n in ph.nodes(xml) if '导入系统目录' in (n.get('content-desc') or '')]
    log(f'「免授权：导入系统目录」按钮 = {btn[0]["box"] if btn else "未找到"}')
    if not btn:
        log('⇒ 未找到入口，结束（不冒称已验证）')
    else:
        ph.tap(btn[0]['cx'], btn[0]['cy'], wait=3.0)
        xml2 = ph.dump('saf_system')
        img2 = ph.shot('saf_02_system_picker', tag='saf')
        focus = ph.focused()
        log(f'系统选择器前台 = {focus} 截图 {img2.size} nonwhite={ph.nonwhite(img2)}')
        nodes = [(n.get('content-desc') or n.get('text') or '')[:40] for n in ph.nodes(xml2)]
        log(f'系统选择器可读节点前 15 = {[d for d in nodes if d][:15]}')
        clickable = ph.clickables(xml2)
        log(f'系统选择器可点节点数 = {len(clickable)}')
        for n in clickable[:10]:
            log(f'   clk box={n["box"]} desc={(n.get("content-desc") or "")[:40]!r}')

    try:
        with open(os.path.join(ph.OUT, 'saf.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(L) + '\n')
    except OSError:
        pass


if __name__ == '__main__':
    main()
