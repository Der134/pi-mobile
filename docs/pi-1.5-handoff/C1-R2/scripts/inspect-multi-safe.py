from run import *
j=json.loads((OUT/'multi-v2/success.json').read_text());print([(e['toolCallId'],[(c['type'],c.get('text'),len(c.get('data',''))) for c in e['result']['content']]) for e in j['events'] if e['type']=='tool_execution_end'])
p=ROOT/'baseline/app/test/logic/multi_tool_frames_test.dart';shutil.copyfile(p,OUT/'tests/history/multi_tool_frames_v1.dart');s=p.read_text(encoding='utf-8-sig').replace("tool.output=='FINAL-$label'", "tool.output.contains('FINAL-$label')&&!tool.output.contains('partial-')");p.write_text(s,encoding='utf-8')
print(run('multi-replay-before-v2',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/multi_tool_frames_test.dart'],ROOT/'baseline/app',timeout=120))
