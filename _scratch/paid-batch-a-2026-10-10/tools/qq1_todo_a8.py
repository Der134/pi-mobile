import io

P = r'F:\workspace\pi-mobile\TODO.md'
s = io.open(P, encoding='utf-8').read()
lines = s.split('\n')
cands = [(i, l) for i, l in enumerate(lines) if 'A8' in l]
print('含 A8 的行：')
for i, l in cands:
    print('  %d: %s' % (i + 1, l[:110]))

# 追加一条独立的收尾登记（不改历史行，避免锚点漂移）
add = ('\n### A8 残余状态（2026-10-10 收尾登记，v1.2.33 / 222）\n'
       '- **导入进度反馈：✅ 已实现**（原生每 25 文件回推 + 不可点掉的「正在导入…／已拷贝 N 个文件」弹窗；契约 16 条；'
       'analyze 0 / 45/45 / 装机）。**真机弹窗截图：⚠️ 未取证** —— 本机 MIUI 的 DocumentsUI 树选择器'
       '（内容条目标签 `clickable=false`、可点容器无文本、坐标点击不导航）**不可节点式自动化**，`EXTRA_INITIAL_URI` 亦无效'
       '（已回退）。⇒ **人工验证路径**见 `pipocket/releases/VERSIONS-v1.2.33.md` §5（30 秒）。\n'
       '- **导入目录进「最近」：✅ 实测满足**（`最近 = default / saf-import-test / Download`）⇒ 先前登记有误已更正。\n'
       '- **若将来要自动化该弹窗**：需图像识别（找弹窗标题「正在导入…」的模板匹配）或改用 App 内自建选择器（不推荐，SAF 是系统能力）。\n')
io.open(P, 'w', encoding='utf-8', newline='\n').write(s.rstrip() + add)
print('已追加 A8 残余状态小节')
