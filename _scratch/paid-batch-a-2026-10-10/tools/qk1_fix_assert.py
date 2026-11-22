import io

P = r'F:\workspace\pi-mobile\pipocket\app\test\logic\a8_import_progress_test.dart'
s = io.open(P, encoding='utf-8').read()

old1 = "check(kt.contains('buildRootUri'), '起点 = 主共享存储根（buildRootUri）');"
new1 = "check(kt.contains('buildDocumentUri'), '起点 = 内部存储（文档 URI）');"
old2 = "check(kt.contains('\"primary\"'), 'root id = primary');"
new2 = "check(kt.contains('\"primary:\"'), 'document id = primary:（必须带冒号，否则 MIUI 停在根列表）');"

assert old1 in s and old2 in s, 'anchor missing'
s = s.replace(old1, new1, 1).replace(old2, new2, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('测试断言已更新为文档 URI 版')
