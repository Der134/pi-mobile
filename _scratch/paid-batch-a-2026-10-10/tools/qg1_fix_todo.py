import io
import re

P = r'F:\workspace\pi-mobile\TODO.md'
s = io.open(P, encoding='utf-8').read()
lines = s.split('\n')
hit = None
for i, l in enumerate(lines):
    if 'A8' in l and ('残余' in l or '进度' in l or '最近' in l):
        hit = i
        break
print('命中行：', hit, '→', (lines[hit][:120] if hit is not None else '无'))
if hit is not None:
    lines[hit] = ('- **A8 残余（2026-10-10 更新）**：① **导入进度反馈** —— ✅ 已实现（原生每 25 文件回推 + 不可点掉的进度弹窗，'
                  '契约 17 条，v1.2.32/221），但**真机进度窗口未取证**（SAF 选择器残留态三次未到「允许」）⇒ 下一步：'
                  '先 `force-stop` 选择器再干净重跑，并考虑加 `EXTRA_INITIAL_URI`；② **导入目录进「最近」** —— ✅ **实测满足**'
                  '（`最近 = default / saf-import-test / Download`）⇒ 先前登记**有误已更正**。')
    io.open(P, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print('已更新 TODO A8 残余行')
