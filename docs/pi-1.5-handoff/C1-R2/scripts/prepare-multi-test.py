from run import *
import gzip
folder=ROOT/'baseline/app/test/logic/fixtures/c1r2-multi';folder.mkdir(parents=True)
meta={}
for mode in ['success','error','abort']:
 src=OUT/'multi-v2'/f'{mode}.rpc.jsonl';data=src.read_bytes();(folder/(mode+'.rpc.jsonl.gz')).write_bytes(gzip.compress(data));j=json.loads((OUT/'multi-v2'/f'{mode}.json').read_text());meta[mode]={'source':src.relative_to(OUT).as_posix(),'sourceSha256':digest(src),'abortAfterEventCount':j.get('abortAfterEventCount'),'events':len(j['events'])}
(folder/'manifest.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
shutil.copyfile(ROOT/'baseline/app/lib/chat_reducer.dart',OUT/'chat_reducer.r2-base.dart')
