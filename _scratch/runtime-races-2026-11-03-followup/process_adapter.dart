import 'dart:async';
import 'dart:convert';
import 'dart:io' as io;

class Process implements io.Process {
  Process(this.pid, this.cwd) {
    stdin = io.IOSink(_Input((line) => receive(jsonDecode(line) as Map<String,dynamic>)));
  }
  Process.real(this.delegate, this.cwd) : pid = delegate!.pid { stdin = delegate!.stdin; }
  static final all = <Process>[];
  static bool realMode = false;
  static bool autoExitOnKill = true;
  static final killedPids = <int>[];
  static String actualSession = '';
  static String actualCwd = '';
  static final commands = <Map<String,dynamic>>[];
  static void Function(Map<String,dynamic>)? onCommand;
  io.Process? delegate;
  @override final int pid;
  final String cwd;
  bool alive = true;
  final out = StreamController<List<int>>();
  final err = StreamController<List<int>>();
  final exited = Completer<int>();
  @override late final io.IOSink stdin;
  @override Stream<List<int>> get stdout => delegate == null ? out.stream : delegate!.stdout.map((bytes) {
    print('TRACE real stdout pid=$pid bytes=${bytes.length} text=${utf8.decode(bytes, allowMalformed:true)}');
    return bytes;
  });
  @override Stream<List<int>> get stderr => delegate?.stderr ?? err.stream;
  @override Future<int> get exitCode => delegate?.exitCode ?? exited.future;
  static Future<Process> start(String exe, List<String> args,
      {String? workingDirectory, Map<String,String>? environment}) async {
    final Process p;
    if (realMode) {
      final raw = await io.Process.start(io.Platform.resolvedExecutable,
          ['--packages=${io.Directory.current.path}/packages.json', '${io.Directory.current.path}/child.dart'],
          workingDirectory: workingDirectory);
      p = Process.real(raw, workingDirectory ?? '');
    } else {
      p = Process(1000 + all.length, workingDirectory ?? '');
    }
    all.add(p);
    print('TRACE process.start pid=${p.pid} cwd=${p.cwd}');
    return p;
  }
  static Future<io.ProcessResult> run(String exe, List<String> args,
      {String? workingDirectory, Map<String,String>? environment}) => throw UnimplementedError('Not exercised');
  void receive(Map<String,dynamic> c) {
    commands.add(c);
    print('TRACE stdin pid=$pid type=${c['type']} id=${c['id']}');
    onCommand?.call(c);
    if (c['type'] == 'abort' || c['type'] == 'hold') return;
    Map<String,dynamic> data = {};
    if (c['type'] == 'switch_session') {
      actualSession = c['sessionPath'] as String;
      final first = io.File(actualSession).readAsLinesSync().first;
      actualCwd = (jsonDecode(first) as Map)['cwd'] as String;
    } else if (c['type'] == 'get_state') {
      data = {'sessionFile': actualSession};
    } else if (c['type'] == 'get_commands') {
      data = {'commands': []};
    }
    send({'type':'response','id':c['id'],'success':true,'data':data});
  }
  void send(Map<String,dynamic> frame, {bool newline = true}) {
    out.add(utf8.encode('${jsonEncode(frame)}${newline ? '\n' : ''}'));
  }
  void finishExit() {
    alive = false;
    if (!exited.isCompleted) { print('TRACE exit pid=$pid'); exited.complete(0); }
  }
  @override bool kill([io.ProcessSignal signal = io.ProcessSignal.sigterm]) {
    killedPids.add(pid);
    print('TRACE kill pid=$pid');
    if (delegate != null) return delegate!.kill(signal);
    if (autoExitOnKill) { finishExit(); out.close(); err.close(); }
    return true;
  }
  Future<void> cleanup() async {
    if (delegate != null) {
      delegate!.kill(io.ProcessSignal.sigkill);
      await delegate!.exitCode;
    } else {
      finishExit();
      unawaited(out.close()); unawaited(err.close());
      await stdin.close();
    }
  }
}
class _Input implements StreamConsumer<List<int>> {
  _Input(this.onLine);
  final void Function(String) onLine;
  @override Future<void> addStream(Stream<List<int>> s) => s.transform(utf8.decoder).transform(const LineSplitter()).forEach(onLine);
  @override Future<void> close() async {}
}
