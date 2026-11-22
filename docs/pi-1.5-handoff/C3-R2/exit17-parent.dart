import 'dart:io';
Future<void> main() async {
  final child = await Process.run(Platform.resolvedExecutable, [Platform.script.resolve('exit17.dart').toFilePath()]);
  stdout.writeln('childExit=${child.exitCode}');
  stdout.writeln('childStdout=${child.stdout}');
  stderr.writeln('childStderr=${child.stderr}');
}
