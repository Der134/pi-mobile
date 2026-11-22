import io

# 测试断言回退（EXTRA_INITIAL_URI 已回退，断言随之删除）
P = r'F:\workspace\pi-mobile\pipocket\app\test\logic\a8_import_progress_test.dart'
s = io.open(P, encoding='utf-8').read()
old = """  print('== Kotlin：SAF 选择器确定起点（2026-10-10 补） ==');
  check(kt.contains('EXTRA_INITIAL_URI'), '给 ACTION_OPEN_DOCUMENT_TREE 设 EXTRA_INITIAL_URI');
  check(kt.contains('buildDocumentUri'), '起点 = 内部存储（文档 URI）');
  check(kt.contains('"primary:"'), 'document id = primary:（必须带冒号，否则 MIUI 停在根列表）');
"""
new = """  print('== Kotlin：SAF 选择器起点 extra —— 实验证伪，已回退（不得复活投机代码） ==');
  check(!kt.contains('EXTRA_INITIAL_URI'), 'EXTRA_INITIAL_URI 已回退（本机 MIUI 不理会该 extra）');
"""
assert old in s, 'anchor assertions'
s = s.replace(old, new, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('断言已回退为「不得含 EXTRA_INITIAL_URI」')
