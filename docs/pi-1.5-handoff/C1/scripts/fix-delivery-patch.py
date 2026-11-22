from run import *
shutil.copyfile(OUT/'patches/C1-v1-stable-partial-tool-results.patch',OUT/'patches/C1-initial-unapplied.patch')
p=ROOT/'prepare-delivery.py';s=p.read_text(encoding='utf-8');s=s.replace("before.read_text(encoding='utf-8')","before.read_bytes().decode('utf-8')").replace("p.read_text(encoding='utf-8')","p.read_bytes().decode('utf-8')").replace("'c1-patch-'+action","'c1-patch-final-'+action");p.write_text(s,encoding='utf-8')
