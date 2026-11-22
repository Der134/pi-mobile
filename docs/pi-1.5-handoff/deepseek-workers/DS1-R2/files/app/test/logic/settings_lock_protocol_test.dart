// DS1 纯逻辑测试：共同 settings 锁协作的 Dart 侧协议 + ConfigStore 事务钩子。
//
// 覆盖：
// ① ConfigStore.update(transaction:) 把读-改-写交给注入事务；change 返回 null 表示放弃写入；
// ② 事务内坏 JSON 仍按 ConfigCorruptException 拒绝且原字节不变（锁事务不绕过解码）；
// ③ 同一文件的事务仍然串行（进程内队列不被注入破坏）；
// ④ runLockedSettingsTransaction 的协议成功、截断、畸形帧、超时、change 抛错路径。
//
// 运行：dart run app/test/logic/settings_lock_protocol_test.dart（或 tools/run-logic-tests.ps1）

import 'dart:async';
import 'dart:convert';
import 'dart:io';

import '../../lib/config_store.dart';
import '../../lib/settings_file_lock.dart';

int failures = 0;
void check(bool ok, String label, [String extra = '']) {
  if (ok) {
    print('  PASS  $label');
  } else {
    failures++;
    print('  FAIL  $label $extra');
  }
}

Future<String> readOrMissing(File f) async =>
    f.existsSync() ? f.readAsStringSync() : '<missing>';

class LineConsumer implements StreamConsumer<List<int>> {
  LineConsumer(this.onLine, this.onClose);
  final void Function(String) onLine;
  final void Function() onClose;
  String buffer = '';
  @override
  Future<void> addStream(Stream<List<int>> stream) async {
    await for (final bytes in stream) {
      buffer += utf8.decode(bytes);
      while (buffer.contains('\n')) {
        final split = buffer.indexOf('\n');
        final line = buffer.substring(0, split);
        buffer = buffer.substring(split + 1);
        onLine(line);
      }
    }
  }

  @override
  Future<void> close() async => onClose();
}

class FakeHelper implements Process {
  FakeHelper({this.frame, this.mode = 'ok'});
  final String? frame;
  final String mode;
  final received = <String>[];
  final out = StreamController<List<int>>();
  final err = StreamController<List<int>>();
  final exited = Completer<int>();
  @override final int pid = 4242;
  @override
  late final IOSink stdin = IOSink(LineConsumer((line) {
    received.add(line);
    if (mode == 'silent') return;
    if (mode == 'throw-on-commit') { finish(3); return; }
    out.add(utf8.encode('${jsonEncode({'committed': true})}\n'));
    finish(0);
  }, () {
    if (!exited.isCompleted) finish(0);
  }));

  FakeHelper start() {
    scheduleMicrotask(() {
      if (mode == 'garbage') {
        out.add(utf8.encode('not-json\n'));
        finish(0);
        return;
      }
      out.add(utf8.encode('${jsonEncode({'text': frame})}\n'));
      if (mode == 'truncated') finish(0);
    });
    return this;
  }

  void finish(int code) {
    if (!exited.isCompleted) exited.complete(code);
    if (!out.isClosed) unawaited(out.close());
    if (!err.isClosed) unawaited(err.close());
  }

  @override Stream<List<int>> get stdout => out.stream;
  @override Stream<List<int>> get stderr => err.stream;
  @override Future<int> get exitCode => exited.future;
  @override bool kill([ProcessSignal signal = ProcessSignal.sigterm]) {
    finish(9);
    return true;
  }
}

Future<void> main() async {
  final root = Directory.systemTemp.createTempSync('ds1-logic-lock-');
  try {
    // ① 注入事务：读-改-写在事务内完成，after 为事务写出的结果。
    final f1 = File('${root.path}/a/settings.json');
    String? handedText;
    var calls = 0;
    await ConfigStore.update(f1, (text) {
      calls++;
      handedText = text;
      final cur = ConfigStore.decode(f1, text);
      cur['app'] = 1;
      return jsonEncode(cur);
    }, transaction: (file, change) async {
      final text = await ConfigStore.readText(file);
      final next = change(text);
      if (next != null && next != text) await ConfigStore.atomicWrite(file, next);
    });
    check(calls == 1, 'transaction change runs exactly once');
    check(handedText == null, 'missing file is handed to change as null');
    check(await readOrMissing(f1) == '{"app":1}', 'transaction write landed',
        await readOrMissing(f1));

    // ② change 返回 null：事务放弃写入，原字节不变。
    final f2 = File('${root.path}/b/settings.json')..createSync(recursive: true);
    f2.writeAsStringSync('{"keep":true}');
    await ConfigStore.update(f2, (text) => null, transaction: (file, change) async {
      final text = await ConfigStore.readText(file);
      final next = change(text);
      if (next != null && next != text) await ConfigStore.atomicWrite(file, next);
    });
    check(await readOrMissing(f2) == '{"keep":true}', 'null change keeps original bytes');

    // ③ 事务内坏 JSON：仍抛 ConfigCorruptException 且原字节保持、有备份。
    final f3 = File('${root.path}/c/settings.json')..createSync(recursive: true);
    final malformed = '{ broken ds1';
    f3.writeAsStringSync(malformed);
    Object? error;
    try {
      await ConfigStore.update(f3, (text) {
        final cur = ConfigStore.decode(f3, text);
        cur['x'] = 1;
        return jsonEncode(cur);
      }, transaction: (file, change) async {
        final text = await ConfigStore.readText(file);
        final next = change(text);
        if (next != null && next != text) await ConfigStore.atomicWrite(file, next);
      });
    } catch (e) {
      error = e;
    }
    final backups = Directory('${root.path}/c')
        .listSync()
        .where((e) => e.path.contains('.corrupt-'))
        .length;
    check(error is ConfigCorruptException, 'corrupt JSON rejected inside transaction',
        error.toString());
    check(await readOrMissing(f3) == malformed, 'corrupt bytes preserved');
    check(backups >= 1, 'corrupt backup created');

    // ④ 进程内队列仍然串行：第二个事务必须等第一个事务完成。
    final f4 = File('${root.path}/d/settings.json')..createSync(recursive: true);
    f4.writeAsStringSync('{}');
    final events = <String>[];
    Future<void> slowUpdate(String name) => ConfigStore.update(f4, (text) {
      final cur = ConfigStore.decode(f4, text);
      cur[name] = true;
      return jsonEncode(cur);
    }, transaction: (file, change) async {
      events.add('start-$name');
      await Future<void>.delayed(const Duration(milliseconds: 30));
      final text = await ConfigStore.readText(file);
      final next = change(text);
      if (next != null && next != text) await ConfigStore.atomicWrite(file, next);
      events.add('end-$name');
    });
    await Future.wait([slowUpdate('one'), slowUpdate('two')]);
    check(events.join(',') == 'start-one,end-one,start-two,end-two',
        'in-process queue serializes transactions', events.join(','));
    final data4 = jsonDecode(f4.readAsStringSync()) as Map<String, dynamic>;
    check(data4['one'] == true && data4['two'] == true,
        'both serialized transactions landed');

    // ⑤ 协议成功路径。
    final ok = FakeHelper(frame: '{"a":1}').start();
    await runLockedSettingsTransaction(ok, (text) => '{"a":2}');
    check(ok.received.length == 1 &&
            (jsonDecode(ok.received.single) as Map<String, dynamic>)['next'] == '{"a":2}',
        'success: next frame delivered to helper');

    // ⑥ next=null 表示放弃写入，仍按协议传递。
    final skip = FakeHelper(frame: null).start();
    await runLockedSettingsTransaction(skip, (text) => null);
    check((jsonDecode(skip.received.single) as Map<String, dynamic>)['next'] == null,
        'null next is transmitted as abandon');

    // ⑦ 截断：辅助进程只发 text 帧就退出 ⇒ SettingsLockException。
    final truncated = FakeHelper(frame: '{"a":1}', mode: 'truncated').start();
    Object? truncatedError;
    try {
      await runLockedSettingsTransaction(truncated, (text) => '{"a":2}');
    } catch (e) {
      truncatedError = e;
    }
    check(truncatedError is SettingsLockException, 'truncated protocol rejected',
        truncatedError.toString());

    // ⑧ 畸形帧：非 JSON 行 ⇒ SettingsLockException。
    final garbage = FakeHelper(frame: null, mode: 'garbage').start();
    Object? garbageError;
    try {
      await runLockedSettingsTransaction(garbage, (text) => '{"a":2}');
    } catch (e) {
      garbageError = e;
    }
    check(garbageError is SettingsLockException, 'malformed frame rejected',
        garbageError.toString());

    // ⑨ 超时：辅助进程不提交 ⇒ SettingsLockException 且进程被终止。
    final silent = FakeHelper(frame: '{"a":1}', mode: 'silent').start();
    Object? timeoutError;
    try {
      await runLockedSettingsTransaction(silent, (text) => '{"a":2}',
          timeout: const Duration(milliseconds: 300));
    } catch (e) {
      timeoutError = e;
    }
    check(timeoutError is SettingsLockException, 'timeout rejected with lock exception',
        timeoutError.toString());
    check(await silent.exitCode.timeout(const Duration(seconds: 2),
            onTimeout: () => -1) == 9,
        'timeout kills the helper process');

    // ⑩ change 抛错：原异常透出（不被吞），辅助进程收到 EOF 后退出。
    final throwing = FakeHelper(frame: '{"a":1}').start();
    Object? changeError;
    try {
      await runLockedSettingsTransaction(throwing, (text) => throw StateError('change-failed'));
    } catch (e) {
      changeError = e;
    }
    check(changeError is StateError && changeError.toString().contains('change-failed'),
        'change error propagates unchanged', changeError.toString());
    check(await throwing.exitCode.timeout(const Duration(seconds: 2),
            onTimeout: () => -1) == 0,
        'helper exits after stdin EOF on change error');
  } finally {
    if (root.existsSync()) root.deleteSync(recursive: true);
  }
  if (failures > 0) {
    print('DS1 锁协议逻辑测试：$failures 项失败');
    exit(1);
  }
  print('DS1 锁协议逻辑测试：全部通过');
}
