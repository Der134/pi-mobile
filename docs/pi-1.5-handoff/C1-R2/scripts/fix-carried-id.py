from run import *
p=ROOT/'baseline/app/lib/chat_reducer.dart';b=p.read_bytes();old=b".where((b) => !present.contains(b.id) && !present.contains(b.toolName))";new=b".where((b) => b.id.isNotEmpty ? !present.contains(b.id) : !present.contains(b.toolName))";assert b.count(old)==1;p.write_bytes(b.replace(old,new))
print(run('multi-replay-after',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/multi_tool_frames_test.dart'],ROOT/'baseline/app',timeout=120))
