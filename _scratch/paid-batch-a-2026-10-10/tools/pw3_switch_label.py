import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\sessions_page.dart'
s = io.open(P, encoding='utf-8').read()

pat = re.compile(
    r"(?P<ind>[ ]*)child: Switch\(\n"
    r"(?P<i2>[ ]*)value: _onlyCurrentWs,\n"
    r"[ ]*onChanged: _svc\.isRunning \? \(v\) => _setOnlyCurrentWs\(v\) : null,\n"
    r"[ ]*materialTapTargetSize: MaterialTapTargetSize\.shrinkWrap,\n"
    r"[ ]*\),")


def rep(m):
    ind = m.group('ind')
    i2 = m.group('i2')
    return (
        f"{ind}// A7 全补（2026-10-10）：Switch 自身无文本，语义树里是孤立可点节点 ⇒ 补标签，\n"
        f"{ind}// 让 TalkBack 读成「只看当前工作区，开关，已关闭」。\n"
        f"{ind}child: Semantics(\n"
        f"{ind}  label: '只看当前工作区',\n"
        f"{ind}  container: true,\n"
        f"{ind}  child: Switch(\n"
        f"{i2}value: _onlyCurrentWs,\n"
        f"{i2}onChanged: _svc.isRunning ? (v) => _setOnlyCurrentWs(v) : null,\n"
        f"{i2}materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,\n"
        f"{ind}  ),\n"
        f"{ind}),")


s2, n = pat.subn(rep, s)
print('替换次数 =', n)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s2)
print('written')
