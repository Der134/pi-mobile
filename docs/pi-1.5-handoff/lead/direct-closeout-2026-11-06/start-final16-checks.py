from pathlib import Path
import json

out = Path(__file__).resolve().parent
final = out / 'FINAL16'
final.mkdir(exist_ok=True)
source = (out / 'VALIDATION/prepare.py').read_text()
source = source.replace("PI-REPACK.json", "PI-V2-REPACK.json")
source = source.replace("prefix='pipocket-final-runtime-20261106-'", "prefix='pipocket-final16-runtime-20261106-'")
(final / 'prepare.py').write_text(source, encoding='utf8')
source = (out / 'VALIDATION/run.py').read_text()
source = source.replace("sys.exit(0 if mode=='reset' else code)", "sys.exit(code)")
(final / 'run.py').write_text(source, encoding='utf8')
source = (out / 'VALIDATION/fixtures.py').read_text()
source = source.split('records=[]', 1)[0]
source = source.replace("script=source.read_text(encoding='utf8')", "script=source.read_text(encoding='utf8')\nscript=script.replace('shutil.rmtree(pristine, ignore_errors=True)', 'assert not pristine.exists()').replace('shutil.rmtree(native, ignore_errors=True)', 'assert not native.exists()').replace('shutil.rmtree(cases_dir, ignore_errors=True)', 'assert not cases_dir.exists()')")
source = source.replace('timeout=90', 'timeout=900')
source += "\n(OUT/'FIXTURE-PREP.json').write_text(json.dumps({'exit':r.returncode,'sourceSha256':sha(source),'adaptedSha256':sha(target),'scope':'Final frozen pi and npm; original manifest13/14 controlled cases and unchanged preservation assertions; no pre-existing roots deleted'},indent=2),encoding='utf8')\nprint(json.dumps({'exit':r.returncode}),flush=True)\n"
(final / 'fixtures.py').write_text(source, encoding='utf8')
print(str(final))
