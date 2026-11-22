from run import *
p=ROOT/'baseline/app/lib/chat_reducer.dart';shutil.copyfile(p,OUT/'chat_reducer.first-fix.dart');s=p.read_bytes();s=s.replace(b"b.id != id || id.isEmpty || !b.runningTool",b"b.id != id || id.isEmpty || !_toolStartedAt.containsKey(id)");p.write_bytes(s)
for folder in ['a','a-v2','a-image']:
 print(run('partial-final-'+folder,['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/c1_stream_replay.dart',str(OUT/folder)],ROOT/'baseline/app',timeout=300))
