"""Replay frozen v2 checks into a fresh output and isolated system temp root."""
import datetime, hashlib, json, os, pathlib, subprocess, sys, tempfile, zipfile
base=pathlib.Path(__file__).resolve().parent
archive=base/'final-v2/candidate-source.zip'
expected='9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c'
h=hashlib.sha256()
with archive.open('rb') as f:
 for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
if h.hexdigest()!=expected:raise RuntimeError('frozen archive hash mismatch')
out=base/('rerun-'+datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f'))
out.mkdir(exist_ok=False)
temp=pathlib.Path(tempfile.mkdtemp(prefix='pipocket-C3-R4-rerun-')).resolve()
repo=temp/'repo-fix';repo.mkdir()
with zipfile.ZipFile(archive) as z:
 bad=z.testzip()
 if bad:raise RuntimeError('archive CRC failed: '+bad)
 for item in z.infolist():
  dest=(repo/item.filename).resolve()
  if not dest.is_relative_to(repo):raise RuntimeError('archive path escape')
 z.extractall(repo)
for name in ('test-tmp-v2','settings-host-support-v2','isolated-localappdata'):(temp/name).mkdir()
script=(base/'final-v2-checks/run_checks.py').read_text(encoding='utf8')
old="temp=pathlib.Path((out.parent/'temp-path.txt').read_text().strip());repo=temp/'repo-fix';app=repo/'app'"
new="temp=pathlib.Path(os.environ['C3_R4_RERUN_TEMP']);repo=temp/'repo-fix';app=repo/'app'"
if old not in script:raise RuntimeError('unexpected check runner')
(out/'run_checks.py').write_text(script.replace(old,new,1),encoding='utf8')
env=dict(os.environ,C3_R4_RERUN_TEMP=str(temp),LOCALAPPDATA=str(temp/'isolated-localappdata'),PUB_CACHE=r'C:\Users\12648\AppData\Local\Pub\Cache')
(out/'rerun-input.json').write_text(json.dumps({'archive_sha256':expected,'temp_root':str(temp),'output':str(out),'pub_cache':env['PUB_CACHE']},indent=2),encoding='utf8')
print('Output:',out,'Temporary root:',temp,flush=True)
p=subprocess.run([sys.executable,str(out/'run_checks.py')],env=env)
print('Exit:',p.returncode,'; retain temporary root until outputs have been audited.',flush=True)
sys.exit(p.returncode)
