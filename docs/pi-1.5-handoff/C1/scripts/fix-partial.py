from run import *
p=ROOT/'baseline/app/lib/chat_reducer.dart';raw=p.read_bytes();nl=b'\r\n' if b'\r\n' in raw else b'\n';s=raw.decode('utf-8').replace('\r\n','\n')
s=s.replace('  bool runningTool = false;\n', '  bool runningTool = false;\n  bool partialToolResult = false;\n',1)
s=s.replace("        if (b.kind != 'tool' || b.output.isNotEmpty || b.images.isNotEmpty) continue;", "        if (b.kind != 'tool' || (!b.partialToolResult && (b.output.isNotEmpty || b.images.isNotEmpty))) continue;",1)
s=s.replace('    b.output = output;\n    b.images.addAll(images);', """    if (b.partialToolResult && isError) {
      if (output.isNotEmpty && output != b.output) {
        b.output = b.output.isEmpty ? output : '${b.output}\\n$output';
      }
      b.images.addAll(images.where((image) =>
          !b.images.any((old) => old.data == image.data && old.mime == image.mime)));
    } else {
      b.output = output;
      b.images
        ..clear()
        ..addAll(images);
    }
    b.partialToolResult = false;""",1)
needle="    if (type == 'tool_execution_end') {"
insert="""    if (type == 'tool_execution_update') {
      final id = (e['toolCallId'] as String?) ?? '';
      final result = (e['partialResult'] as Map?)?.cast<String, dynamic>();
      for (final msg in msgs.reversed) {
        for (final b in msg.blocks.reversed) {
          if (b.kind != 'tool' || b.id != id || id.isEmpty || !b.runningTool) continue;
          b.output = contentText(result?['content']);
          b.images
            ..clear()
            ..addAll(imageParts(result?['content']));
          b.partialToolResult = true;
          o.structural = true;
          return o;
        }
      }
      return o;
    }
"""
assert needle in s;s=s.replace(needle,insert+needle,1);p.write_bytes(s.replace('\n',nl.decode()).encode('utf-8'))
for folder in ['a','a-v2','a-image']:
 r=run('partial-after-'+folder,['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/c1_stream_replay.dart',str(OUT/folder)],ROOT/'baseline/app',timeout=300);print(r)
