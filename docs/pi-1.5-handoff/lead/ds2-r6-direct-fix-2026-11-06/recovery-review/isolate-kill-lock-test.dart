import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'package:pipocket/asset_transaction_lock.dart';

void child(List<Object> args) async {
  final host = args[0] as SendPort;
  final root = Directory(args[1] as String);
  await AssetTransactionLock.run(root, () async {
    host.send('locked');
    await Completer<void>().future;
  });
}

Future<void> main() async {
  final root = await Directory.systemTemp.createTemp('pipocket-isolate-kill-');
  final ready = ReceivePort();
  final exited = ReceivePort();
  final isolate = await Isolate.spawn(child, [ready.sendPort, root.path],
      onExit: exited.sendPort);
  try {
    if (await ready.first.timeout(const Duration(seconds: 10)) != 'locked') {
      throw StateError('isolate did not acquire lock');
    }
    isolate.kill(priority: Isolate.immediate);
    await exited.first.timeout(const Duration(seconds: 10));
    final watch = Stopwatch()..start();
    Object? failure;
    try {
      await AssetTransactionLock.run(root, () async {});
    } catch (e) {
      failure = e;
    }
    print(jsonEncode({'root': root.path, 'isolateExited': true, 'reacquired': failure == null,
      'elapsedMs': watch.elapsedMilliseconds, 'error': failure?.toString()}));
  } finally {
    ready.close();
    exited.close();
    // The parent process removes its own root after this process exits.
  }
}
