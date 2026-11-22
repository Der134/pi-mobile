from run import *
for name in ['STREAM-SUMMARY.json','COMPACTION-COUNTS.json','COVERAGE.json','COVERAGE.md']:
 q=OUT/'history'/name;q.parent.mkdir(exist_ok=True);shutil.copyfile(OUT/name,q)
s=(ROOT/'summarize.py').read_text(encoding='utf-8').replace("['a','a-v2','a-image']","['a','a-v2','a-image','a-fresh']").replace("('q-litellm-v2','c1-litellm'),('q-oauth-v2','github-copilot')","('q-final-litellm','c1-litellm'),('q-final-copilot','github-copilot')")
# Avoid moving already archived historical patches; rest is read-only aggregation.
(ROOT/'summarize-final.py').write_text(s,encoding='utf-8')
print(run('replay-final-a-fresh',['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','run','test/logic/c1_stream_replay.dart',str(OUT/'a-fresh')],ROOT/'baseline/app',timeout=300))
