import pathlib,subprocess,os,json,time,difflib
out=pathlib.Path(__file__).parent;final=out/'final-ui';base=pathlib.Path((final/'temp-path.txt').read_text().strip())
trace=base/'trace-repo';app=trace/'app';app.mkdir(parents=True,exist_ok=False)
env=dict(os.environ,TEMP=str(base/'test-tmp'),TMP=str(base/'test-tmp'),TMPDIR=str(base/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
def run(name,cmd,cwd,allowed=(0,)):
 t=time.time()
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:p=subprocess.run(list(map(str,cmd)),cwd=cwd,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':list(map(str,cmd)),'cwd':str(cwd),'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'trace-commands.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode not in allowed:raise RuntimeError(name)
run('trace-copy',['robocopy',base/'repo/app',app,'/E','/XD','build','.dart_tool','.gradle','.gradle-kotlin','/XF','key.properties','local.properties','/NFL','/NDL','/NJH','/NJS','/NP'],base,tuple(range(8)))
src=app/'lib/engine_service.dart';before=src.read_text(encoding='utf8')
marker='''  void _onLine(EngineGeneration g, String raw) {
    if (!_owns(g)) return;'''
replacement='''  // C3-R3 diagnostic build only. Never enabled in normal builds.
  void _c3Trace(EngineGeneration g, String phase,
      {String? id, String? raw, bool? completed}) {
    if (!const bool.fromEnvironment('C3_R3_TRACE')) return;
    try {
      final row = <String, dynamic>{
        'phase': phase,
        'generation': g.generationId,
        'pendingIds': g.pending.keys.toList(),
        'id': id,
        'completed': completed,
        'raw': raw,
        'at': DateTime.now().toIso8601String(),
      };
      File(g.spec.supportPath + '/probe-c3-r3-rpc.jsonl')
          .writeAsStringSync(jsonEncode(row) + '\\n', mode: FileMode.append);
    } catch (_) {}
  }

  void _onLine(EngineGeneration g, String raw) {
    _c3Trace(g, _owns(g) ? 'line' : 'stale-line', raw: raw);
    if (!_owns(g)) return;'''
if before.count(marker)!=1:raise RuntimeError('onLine anchor')
s=before.replace(marker,replacement)
s=s.replace('''      pending?.timer?.cancel();
      if (pending != null && !pending.completer.isCompleted) pending.completer.complete(obj);''','''      pending?.timer?.cancel();
      _c3Trace(g, 'response', id: rid,
          completed: pending != null && !pending.completer.isCompleted);
      if (pending != null && !pending.completer.isCompleted) pending.completer.complete(obj);''')
s=s.replace('''    g.pending[id] = pending;
    final diagFrames''','''    g.pending[id] = pending;
    _c3Trace(g, 'send', id: id, raw: frame);
    final diagFrames''')
s=s.replace('''      if (identical(g.pending.remove(id), pending)) {
        g.diagSentAt''','''      if (identical(g.pending.remove(id), pending)) {
        _c3Trace(g, 'timeout', id: id, completed: true);
        g.diagSentAt''')
s=s.replace('''  void _failPending(EngineGeneration g, RpcException error) {
    for (final pending in g.pending.values)''','''  void _failPending(EngineGeneration g, RpcException error) {
    _c3Trace(g, 'fail-pending');
    for (final pending in g.pending.values)''')
s=s.replace('''    g.pending.clear(); g.diagSentAt.clear(); g.diagSentType.clear();
  }''','''    g.pending.clear(); g.diagSentAt.clear(); g.diagSentType.clear();
    _c3Trace(g, 'pending-cleared');
  }''')
for phrase in ("_c3Trace(g, 'response'","_c3Trace(g, 'send'","_c3Trace(g, 'timeout'","_c3Trace(g, 'pending-cleared'"):
 if phrase not in s:raise RuntimeError('missing instrumentation '+phrase)
src.write_text(s,encoding='utf8',newline='\n')
diff=''.join(difflib.unified_diff(before.splitlines(keepends=True),s.splitlines(keepends=True),fromfile='a/app/lib/engine_service.dart',tofile='b/app/lib/engine_service.dart'))
(out/'trace-only.patch').write_text(diff,encoding='utf8',newline='\n')
lock=app/'pubspec.lock';original=lock.read_bytes()
run('trace-pub',[r'F:\flutter-sdk\bin\flutter.bat','pub','get','--offline','--enforce-lockfile'],app)
if lock.read_bytes().replace(b'\r\n',b'\n')!=original.replace(b'\r\n',b'\n'):raise RuntimeError('lock changed')
lock.write_bytes(original)
run('trace-analyze',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','analyze'],app)
run('trace-runtime',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','--dart-define=C3_R3_TRACE=true','test/runtime/engine_lifecycle_test.dart','test/runtime/engine_temp_test.dart','test/runtime/composer_overflow_test.dart','--reporter','expanded'],app)
print('trace build candidate isolated',trace,flush=True)
