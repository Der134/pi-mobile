import 'dart:io';

Future<void> main(List<String> args) async {
  if (args.contains('--exit17')) exit(17);
  final child = await Process.run(
    Platform.resolvedExecutable,
    [Platform.script.toFilePath(), '--exit17'],
  );
  if (child.exitCode != 17) {
    throw StateError('Dart child exit=${child.exitCode}, expected 17');
  }
  print('Dart child exit=17');

  final server = await HttpServer.bind(InternetAddress.loopbackIPv4, 0);
  final accepted = server.first.then(WebSocketTransformer.upgrade);
  final client = await WebSocket.connect('ws://127.0.0.1:${server.port}')
      .timeout(const Duration(seconds: 10));
  final peer = await accepted.timeout(const Duration(seconds: 10));
  try {
    final received = peer.first.timeout(const Duration(seconds: 10));
    client.add('probe-loopback');
    if (await received != 'probe-loopback') {
      throw StateError('Loopback WebSocket payload mismatch');
    }
    print('Loopback WebSocket payload verified');
  } finally {
    await client.close();
    await peer.close();
    await server.close(force: true);
  }
}
