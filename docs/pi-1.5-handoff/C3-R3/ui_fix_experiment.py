import pathlib,subprocess,os,time,json,difflib
out=pathlib.Path(__file__).parent;temp=pathlib.Path((out/'temp-path.txt').read_text().strip());app=temp/'ui-experiment/app'
src=app/'lib/ui/chat.dart';before=src.read_text(encoding='utf8')
old='''          child: Row(children: [
            statsBar!,
            if (!dense && hintLine != null) ...['''
new='''          child: Row(children: [
            Flexible(
              flex: 3,
              child: FittedBox(
                fit: BoxFit.scaleDown,
                alignment: Alignment.centerLeft,
                child: statsBar!,
              ),
            ),
            if (!dense && hintLine != null) ...['''
if before.count(old)!=1:raise RuntimeError('layout anchor mismatch')
after=before.replace(old,new)
src.write_text(after,encoding='utf8',newline='\n')
patch=''.join(difflib.unified_diff(before.splitlines(keepends=True),after.splitlines(keepends=True),fromfile='a/app/lib/ui/chat.dart',tofile='b/app/lib/ui/chat.dart'))
(out/'composer-overflow-experimental.patch').write_text(patch,encoding='utf8',newline='\n')
test=app/'test/runtime/composer_overflow_test.dart';s=test.read_text(encoding='utf8')
s=s.replace('    final focus = FocusNode();','    final focus = FocusNode();\n    var clicked = false;')
s=s.replace('        statsBar: Row(mainAxisSize: MainAxisSize.min, children: [','        statsBar: InkWell(onTap: () => clicked = true, child: Row(mainAxisSize: MainAxisSize.min, children: [')
s=s.replace('        ]),\n      )),','        ])),\n      )),')
s=s.replace("    expect(find.text('120 tok · 缓存命中 0.0%'), findsOneWidget);","    expect(find.text('120 tok · 缓存命中 0.0%'), findsOneWidget);\n    await tester.tap(find.text('1 轮 · 1 步 · 10000 tok/s'));\n    expect(clicked, isTrue);")
test.write_text(s,encoding='utf8');(out/'composer_overflow_fixed_test.dart').write_text(s,encoding='utf8')
env=dict(os.environ,TEMP=str(temp/'test-tmp'),TMP=str(temp/'test-tmp'),TMPDIR=str(temp/'test-tmp'),DART_SUPPRESS_ANALYTICS='true')
for name,cmd in [('ui-after',[r'F:\flutter-sdk\bin\flutter.bat','test','--no-pub','test/runtime/composer_overflow_test.dart','--reporter','expanded']),('ui-analyze',[r'F:\flutter-sdk\bin\cache\dart-sdk\bin\dart.exe','analyze'])]:
 t=time.time()
 with (out/(name+'.stdout')).open('wb') as a,(out/(name+'.stderr')).open('wb') as b:p=subprocess.run(cmd,cwd=app,env=env,stdout=a,stderr=b)
 row={'name':name,'argv':cmd,'exit':p.returncode,'seconds':round(time.time()-t,3)}
 with (out/'ui-experiment.jsonl').open('a',encoding='utf8') as f:f.write(json.dumps(row)+'\n')
 print(name,p.returncode,flush=True)
 if p.returncode:raise SystemExit(1)
