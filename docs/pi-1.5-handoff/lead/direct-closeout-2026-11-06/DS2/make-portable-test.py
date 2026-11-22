from pathlib import Path
import json
out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
text=(out/'probe-scripts.py').read_text(encoding='utf8')
old='''out=Path(__file__).resolve().parent
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])
candidate=work/'candidate'
os.environ['TEMP']=os.environ['TMP']=str(work/'test-temp')'''
new='''import argparse
parser=argparse.ArgumentParser(description='No-device direct-closeout safety checks; actual runner plus fake transport')
parser.add_argument('--out',required=True)
args=parser.parse_args()
candidate=Path(__file__).resolve().parents[1]
out=Path(args.out).resolve()
if not Path(args.out).is_absolute() or out.exists() or out.is_relative_to(candidate):
    parser.error('--out must be a new absolute directory outside the delivery tree')
out.mkdir(parents=True)
work=out
(work/'test-temp').mkdir()
os.environ['TEMP']=os.environ['TMP']=str(work/'test-temp')'''
assert text.count(old)==1;text=text.replace(old,new).replace('tag=sys.argv[1]',"tag='green'")
extra='''
# A persisted host output path must not redirect later save_series calls.
guard_root=Path(tempfile.mkdtemp(prefix='input-guards-',dir=work/'test-temp'))
exp={'serial':'FAKE','packageName':E.PACKAGE,'candidateApkKind':'debug','candidateApkSha256':'a'*64}
current=common.make_series(exp,str(guard_root))
current['outDir']=str(guard_root/'must-not-be-created')
common.save_json(str(guard_root/common.SERIES_FILE),current)
loaded=common.load_series(str(guard_root),exp)
assert loaded['outDir']==str(guard_root)
common.save_series(loaded)
assert not (guard_root/'must-not-be-created').exists()
for value in ['../foreign','/absolute','..','\\\\foreign']:
    broken=dict(loaded,run_id=value)
    common.save_json(str(guard_root/common.SERIES_FILE),broken)
    try:
        common.load_series(str(guard_root),exp)
        raise AssertionError('unsafe series accepted: '+value)
    except common.InputRejected:pass
for value in ['../foreign.png','/absolute.png','..\\\\foreign.png']:
    try:
        app.saved_artifact(str(guard_root),value)
        raise AssertionError('foreign artifact accepted: '+value)
    except common.InputRejected:pass
print('input/host-artifact guards passed; zero device actions')
'''
text+=extra
(work/'candidate/tests/test_safety_closeout.py').write_text(text,encoding='utf8',newline='\n')
print('Portable safety test created; output must be new and outside delivery')
