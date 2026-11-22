import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:isolate';

Future<void> child(List<Object> args) async {
  final host = args[0] as SendPort;
  final marker = args[1] as String;
  final process = await Process.start(Platform.resolvedExecutable,
      [Platform.script.toFilePath(), 'helper', marker]);
  final lines = StreamIterator(process.stdout.transform(utf8.decoder).transform(const LineSplitter()));
  if (!await lines.moveNext() || lines.current != 'ready') throw StateError('helper not ready');
  host.send(process.pid);
  await Completer<void>().future;
}

Future<void> main(List<String> args) async {
  if (args.isNotEmpty && args.first == 'helper') {
    stdout.writeln('ready');
    await stdin.drain<void>();
    await File(args[1]).writeAsString('eof');
    return;
  }
  final root = await Directory.systemTemp.createTemp('pipocket-isolate-pipe-');
  final marker = File('${root.path}/eof');
  final ready = ReceivePort();
  final exited = ReceivePort();
  final isolate = await Isolate.spawn(child, [ready.sendPort, marker.path], onExit: exited.sendPort);
  final pid = await ready.first.timeout(const Duration(seconds: 10)) as int;
  isolate.kill(priority: Isolate.immediate);
  await exited.first.timeout(const Duration(seconds: 10));
  final watch = Stopwatch()..start();
  while (!marker.existsSync() && watch.elapsed < const Duration(seconds: 5)) {
    await Future<void>.delayed(const Duration(milliseconds: 50));
  }
  stdout.writeln(jsonEncode({'root': root.path, 'helperPid': pid, 'isolateExited': true,
    'pipeEofObserved': marker.existsSync(), 'elapsedMs': watch.elapsedMilliseconds}));
  ready.close(); exited.close();
}
