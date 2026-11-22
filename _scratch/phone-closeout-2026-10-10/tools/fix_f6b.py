"""F6 第二轮：输入后按对话框标题定位「安装」按钮 → 捕确认框（安全提示 + 我已了解，安装）。"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ph  # noqa: E402
import spots1  # noqa: E402

L = []


def log(m):
    L.append(str(m))
    ph.log('[f6b] ' + str(m))


def main():
    ph.keep_awake(True)
    ph.font_scale('1.0')
    ph.rotate('portrait')
    ph.assert_foreground('f6b-start')
    xml = spots1.settings_find('列出已安装', 'f6b_find')
    inst = [n for n in ph.nodes(xml) if (n.get('content-desc') or '').strip() == '安装']
    ph.tap(inst[0]['cx'], inst[0]['cy'], wait=2.0)
    dlg = ph.dump('f6b_dlg1')
    title = [n for n in ph.nodes(dlg) if (n.get('content-desc') or '').strip() == '安装扩展 / 技能包']
    fields = [n for n in ph.nodes(dlg) if (n.get('class') or '').endswith('EditText')]
    log('标题/输入框 = ' + repr((bool(title), bool(fields))))
    if not (title and fields):
        return
    tbox = title[0]['box']
    ph.tap(fields[0]['cx'], fields[0]['cy'], wait=1.2)
    ph.sh('input', 'text', './probe/no-install')
    time.sleep(0.8)
    v = ph.dump('f6b_typed')
    log('输入回读 = ' + repr([n.get('text') for n in ph.nodes(v) if (n.get('class') or '').endswith('EditText')]))
    goto = [n for n in ph.nodes(v) if (n.get('content-desc') or '').strip() == '安装'
            and n['box'][1] > tbox[3]]
    goto.sort(key=lambda n: n['box'][1])
    log('对话框内安装按钮 = ' + repr([n['box'] for n in goto]))
    if not goto:
        return
    # 收起键盘不影响按钮（按钮在键盘上方）；直接点
    ph.tap(goto[0]['cx'], goto[0]['cy'], wait=2.0)
    conf = ph.dump('f6b_confirm')
    log('确认框文本 = ' + repr([t for t in spots1.texts(conf) if t][:20]))
    ph.shot('f6b_confirm', tag='f6b')
    # 取消确认框 + 关掉可能还在的输入框
    for _ in range(3):
        x = ph.dump('f6b_cancel')
        cans = [n for n in ph.nodes(x) if (n.get('content-desc') or '').strip() == '取消'
                and n.get('clickable') == 'true']
        if not cans:
            break
        ph.tap(cans[-1]['cx'], cans[-1]['cy'], wait=1.0)
    with open(os.path.join(ph.OUT, 'f6b.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
