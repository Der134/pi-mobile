import io
import re

P = r'F:\workspace\pi-mobile\pipocket\app\lib\ui\sessions_page.dart'
s = io.open(P, encoding='utf-8').read()

# ① 撤回 MergeSemantics 插入（含两行注释），恢复原 `child: Row(...`
pat = re.compile(
    r"                // A7 全补（2026-10-10）：开关自身无文本 ⇒ 用 MergeSemantics 把「全部工作区/当前工作区 N/M」\n"
    r"                // 这行标签并进开关语义，TalkBack 才会读成「只看当前工作区，开关，已关闭」而不是孤立的「开关」。\n"
    r"                child: MergeSemantics\(\n\s*child: Row\(mainAxisSize: MainAxisSize\.min, children: \[")
s2, n1 = pat.subn("                child: Row(mainAxisSize: MainAxisSize.min, children: [", s)
print('撤回 MergeSemantics：', n1)

# ② 给 Switch 包 Semantics(label:)
old = """                   SizedBox(
                     height: 22,
                     child: Switch(
                       value: _onlyCurrentWs,
                       onChanged: _svc.isRunning ? (v) => _setOnlyCurrentWs(v) : null,
                       materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
                     ),
                   ),"""
new = """                   SizedBox(
                     height: 22,
                     // A7 全补（2026-10-10）：Switch 自身无文本，语义树里是一个孤立可点节点 ⇒ 补标签，
                     // 让 TalkBack 读成「只看当前工作区，开关，已关闭」，而不是只有「开关」。
                     child: Semantics(
                       label: '只看当前工作区',
                       container: true,
                       child: Switch(
                         value: _onlyCurrentWs,
                         onChanged: _svc.isRunning ? (v) => _setOnlyCurrentWs(v) : null,
                         materialTapTargetSize: MaterialTapTargetSize.shrinkWrap,
                       ),
                     ),
                   ),"""
s3, n2 = s2.replace(old, new), s2.count(old)
print('Switch 加语义标签：', n2)

io.open(P, 'w', encoding='utf-8', newline='\n').write(s3)
print('written')
