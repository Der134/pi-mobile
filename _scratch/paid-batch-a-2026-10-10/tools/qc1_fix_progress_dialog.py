import io

P = r'F:\workspace\pi-mobile\pipocket\app\lib\dir_picker.dart'
s = io.open(P, encoding='utf-8').read()

start = s.find('    if (go != true || !mounted) return;')
end = s.find('    if (path == null) {', start)
assert start >= 0 and end > start, 'anchor block not found'

new_block = '''    if (go != true || !mounted) return;
    // A8 残余（2026-10-10）：导入期间显示**进度**（原生每 25 个文件回推一次计数）。
    // 弹窗不可点掉：拷贝在原生后台线程进行，中途关掉不会取消，只会让人误以为已停止。
    var copied = 0;
    WorkspaceManager.onImportProgress = (n) => copied = n;
    Timer? ticker;
    final progress = showDialog<void>(
      context: context,
      barrierDismissible: false,
      builder: (ctx) => StatefulBuilder(builder: (ctx, setInner) {
        // 300ms 轮询刷新文案（比每条进度都重建更稳）
        ticker ??= Timer.periodic(const Duration(milliseconds: 300), (_) {
          if (ctx.mounted) setInner(() {});
        });
        return AlertDialog(
          title: const Text('正在导入…'),
          content: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Row(children: [
                  SizedBox(
                      width: 18,
                      height: 18,
                      child: CircularProgressIndicator(strokeWidth: 2, color: t.accent)),
                  const SizedBox(width: 10),
                  Text('已拷贝 $copied 个文件', style: piText(t, size: 13, color: t.text)),
                ]),
                const SizedBox(height: 8),
                Text('大目录可能需要一会儿（上限 5000 个文件）。',
                    style: piText(t, size: 11.5, color: t.text2, height: 1.5)),
              ]),
        );
      }),
    );
    final path = await _ws.importDirectoryViaSaf();
    WorkspaceManager.onImportProgress = null;
    ticker?.cancel();
    if (mounted) Navigator.of(context, rootNavigator: true).pop(); // 关进度弹窗
    await progress;
    if (!mounted) return;
'''
s = s[:start] + new_block + s[end:]

# 需要 dart:async 的 Timer
if "import 'dart:async';" not in s:
    s = s.replace("import 'dart:io';", "import 'dart:async';\nimport 'dart:io';", 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('dir_picker 进度弹窗已修正；dart:async 引入 =', "import 'dart:async';" in s)
