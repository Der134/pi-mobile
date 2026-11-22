import 'dart:io';
import 'dart:convert';
Future<void> main() async {
  await for (final line in stdin.transform(utf8.decoder).transform(const LineSplitter())) {
    final cmd = jsonDecode(line) as Map;
    if (cmd['type'] == 'tail_probe' || cmd['type'] == 'tail_probe_nl') {
      stdout.write(jsonEncode({'type':'response','id':cmd['id'],'success':true,'data':{'marker':'FINAL-RESPONSE'}}));
      if (cmd['type'] == 'tail_probe_nl') stdout.write('\n');
      await stdout.flush();
      exit(0);
    }
    stdout.writeln(jsonEncode({'type':'response','id':cmd['id'],'success':true,'data':{'commands':[]}}));
    await stdout.flush();
  }
}
