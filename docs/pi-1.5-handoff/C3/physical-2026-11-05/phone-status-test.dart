import 'dart:io';
import '../files/app/lib/async_runs.dart';

void main() {
  final root = Directory.fromUri(Platform.script.resolve('runs/'));
  for (final dir in root.listSync().whereType<Directory>()) {
    final id = dir.uri.pathSegments.where((s) => s.isNotEmpty).last;
    final status = File('${dir.path}/status.json').readAsStringSync();
    final run = parseAsyncRun(runId: id, statusText: status);
    if (run?.state != '已完成' || run?.live != false) {
      throw StateError('$id unexpected ${run?.state}');
    }
    print('$id: complete without log or terminal');
  }
}
