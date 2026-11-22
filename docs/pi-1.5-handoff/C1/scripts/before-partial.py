from run import *
p=ROOT/'baseline/app/test/logic/c1_stream_replay.dart';s=p.read_text(encoding='utf-8');s=s.replace("if (!file.path.contains('interrupt')) {", "if (!file.path.contains('interrupt') && !file.path.contains('abort-stream')) {")
s=s.replace("if (file.path.contains('abort-tool')) require(tools.single.aborted, '${file.path}: abort state lost');", """if (file.path.contains('abort-tool')) {
          require(tools.single.aborted, '${file.path}: abort state lost');
          require(tools.single.output.contains('C1-PARTIAL 中文'), '${file.path}: partial tool text lost');
          final partial = input.where((e) => e['type'] == 'tool_execution_update')
              .expand((e) => (e['partialResult']['content'] as List)).where((c) => c['type'] == 'image').toList();
          if (partial.isNotEmpty) {
            require(tools.single.images.length == partial.length, '${file.path}: partial tool image lost or duplicated');
            require(tools.single.images.single.data == partial.single['data'], '${file.path}: partial image bytes changed');
          }
        }""")
p.write_text(s,encoding='utf-8')
for folder in ['a','a-image']:
 r=run('partial-before-'+folder,['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/c1_stream_replay.dart',str(OUT/folder)],ROOT/'baseline/app',timeout=180);print(r)
source=ROOT/'baseline/app/lib/chat_reducer.dart';shutil.copyfile(source,OUT/'chat_reducer.before.dart')
