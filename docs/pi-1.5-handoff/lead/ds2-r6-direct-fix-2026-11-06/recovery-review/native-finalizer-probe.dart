import 'dart:async';
import 'dart:convert';
import 'dart:ffi';
import 'dart:io';
import 'dart:isolate';

final class Kept implements Finalizable {}
Kept? kept;
NativeFinalizer? finalizer;

Future<void> child(List<Object> args) async {
  final ready = args[0] as SendPort;
  final pointer = Pointer<Int32>.fromAddress(args[1] as int);
  final library = DynamicLibrary.open(args[2] as String);
  finalizer = NativeFinalizer(library.lookup<NativeFunction<Void Function(Pointer<Void>)>>('mark_finalized'));
  kept = Kept();
  finalizer!.attach(kept!, pointer.cast());
  ready.send('attached');
  await Completer<void>().future;
}

Future<void> main(List<String> args) async {
  final library = DynamicLibrary.open('msvcrt.dll');
  final alloc = library.lookupFunction<Pointer<Void> Function(IntPtr), Pointer<Void> Function(int)>('malloc');
  final pointer = alloc(4).cast<Int32>();
  if (pointer.address == 0) throw StateError('malloc failed');
  pointer.value = 0;
  final ready = ReceivePort();
  final exited = ReceivePort();
  final isolate = await Isolate.spawn(child, [ready.sendPort, pointer.address, args.single], onExit: exited.sendPort);
  if (await ready.first.timeout(const Duration(seconds: 10)) != 'attached') throw StateError('attach failed');
  isolate.kill(priority: Isolate.immediate);
  await exited.first.timeout(const Duration(seconds: 10));
  final watch = Stopwatch()..start();
  while (watch.elapsed < const Duration(seconds: 10) && pointer.value == 0) {
    final pressure = List<int>.filled(200000, 7);
    if (pressure.first != 7) throw StateError('unexpected');
    await Future<void>.delayed(const Duration(milliseconds: 50));
  }
  stdout.writeln(jsonEncode({'isolateExited': true, 'processAlive': true,
    'callbackObserved': pointer.value == 1, 'elapsedMs': watch.elapsedMilliseconds,
    'note': 'A single observation cannot establish timing guarantee.'}));
  ready.close(); exited.close();
  // Leave the four-byte allocation alive until process exit; the callback may
  // run after observation and must never dereference freed memory.
}
