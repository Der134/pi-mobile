import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'package:pipocket/asset_transaction_lock.dart';

Future<void> coordinator(List<Object> args) async {
  final ownerReady = args[0] as SendPort;
  final observer = args[1] as SendPort;
  final root = Directory(args[2] as String);
  final control = ReceivePort();
  ownerReady.send(control.sendPort);
  final messages = StreamIterator(control);
  try {
    if (!await messages.moveNext() || messages.current != 'acquire') return;
    await AssetTransactionLock.run(root, () async {
      observer.send('acquired');
      if (!await messages.moveNext() || messages.current != 'owner-died') {
        throw StateError('unexpected control message');
      }
    });
    observer.send('released');
  } finally {
    await messages.cancel();
    control.close();
  }
}

Future<void> owner(List<Object> args) async {
  final observer = args[0] as SendPort;
  final root = args[1] as String;
  final ready = ReceivePort();
  await Isolate.spawn(coordinator, [ready.sendPort, observer, root]);
  final coordinatorPort = await ready.first as SendPort;
  Isolate.current.addOnExitListener(coordinatorPort, response: 'owner-died');
  coordinatorPort.send('acquire');
  await Completer<void>().future;
}

Future<void> main() async {
  final root = await Directory.systemTemp.createTemp('pipocket-isolate-coordinator-');
  final observe = ReceivePort();
  final messages = StreamIterator(observe);
  final exited = ReceivePort();
  final isolate = await Isolate.spawn(owner, [observe.sendPort, root.path], onExit: exited.sendPort);
  try {
    if (!await messages.moveNext() || messages.current != 'acquired') throw StateError('not acquired');
    isolate.kill(priority: Isolate.immediate);
    await exited.first.timeout(const Duration(seconds: 10));
    final watch = Stopwatch()..start();
    if (!await messages.moveNext().timeout(const Duration(seconds: 10)) || messages.current != 'released') {
      throw StateError('coordinator did not release');
    }
    await AssetTransactionLock.run(root, () async {});
    stdout.writeln(jsonEncode({'ownerKilled': true, 'coordinatorReleased': true,
      'reacquired': true, 'elapsedMs': watch.elapsedMilliseconds}));
  } finally {
    await messages.cancel(); observe.close(); exited.close();
    if (await root.exists()) await root.delete(recursive: true);
  }
}
