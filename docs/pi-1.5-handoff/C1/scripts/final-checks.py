from run import *
p=ROOT/'baseline/app/test/logic/c1_stream_replay.dart';s=p.read_text(encoding='utf-8');s=s.replace('        reducer.handleEvent(event);',"""        reducer.handleEvent(event);
        if (event['type'] == 'tool_execution_update') {
          final tool = reducer.msgs.expand((m) => m.blocks).singleWhere((b) => b.id == event['toolCallId']);
          require(tool.output == reducer.contentText(event['partialResult']['content']), '${file.path}: partial update missing');
          require(tool.images.length == reducer.imageParts(event['partialResult']['content']).length, '${file.path}: partial image missing before end');
        }""")
s=s.replace("require(!tools.single.runningTool,", "require(!tools.single.partialToolResult, '${file.path}: partial state remains after end');\n        require(!tools.single.runningTool,")
p.write_text(s,encoding='utf-8')
for folder in ['a','a-v2','a-image']:
 r=run('replay-final-'+folder,['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/c1_stream_replay.dart',str(OUT/folder)],ROOT/'baseline/app',timeout=300);print(r);assert r['exitCode']==0
r=run('analyze-final',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','analyze'],ROOT/'baseline/app',timeout=600);print(r)
r=run('logic-final',['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'baseline/tools/run-logic-tests.ps1')],ROOT/'baseline',timeout=3600);print(r)
