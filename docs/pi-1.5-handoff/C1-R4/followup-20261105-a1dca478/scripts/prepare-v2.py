from pathlib import Path
r=Path(__file__).parent;s=(r/'prepare-delivery.py').read_text(encoding='utf8').replace('Path(s)','pathlib.Path(s)').replace("archive=Path(binding['archive'])","archive=pathlib.Path(binding['archive'])").replace("test=root/'patch-validation'","test=root/'patch-validation-v2'").replace("run('repro-path-'","run('repro-path-v2-'")
(r/'prepare-delivery-v2.py').write_text(s,encoding='utf8')
