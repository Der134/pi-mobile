import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';
import 'dart:typed_data';

Future<void> writer(List<Object> args) async {
  final host = args[0] as SendPort;
  final path = args[1] as String;
  final file = await File(path).open(mode: FileMode.write);
  host.send('ready');
  while (true) {
    await file.writeFrom(Uint8List(512 * 1024));
  }
}

Future<void> main() async {
  final root = await Directory.systemTemp.createTemp('pipocket-isolate-io-');
  final out = File('${root.path}/sample.bin');
  final ready = ReceivePort();
  final exited = ReceivePort();
  final isolate = await Isolate.spawn(writer, [ready.sendPort, out.path], onExit: exited.sendPort);
  try {
    if (await ready.first.timeout(const Duration(seconds: 10)) != 'ready') throw StateError('not ready');
    isolate.kill(priority: Isolate.immediate);
    await exited.first.timeout(const Duration(seconds: 10));
    final atExit = await out.length();
    await Future<void>.delayed(const Duration(milliseconds: 250));
    final after = await out.length();
    Object? moveError;
    try {
      await out.rename('${root.path}/moved.bin');
    } catch (e) {
      moveError = e;
    }
    stdout.writeln(jsonEncode({'root': root.path, 'atExitBytes': atExit, 'after250msBytes': after,
      'grewAfterExit': after > atExit, 'renameSucceeded': moveError == null,
      'renameError': moveError?.toString()}));
  } finally {
    ready.close(); exited.close();
    // Parent deletes its dedicated root after process exit closes descriptors.
  }
}
