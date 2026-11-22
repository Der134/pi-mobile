import pathlib,shutil
out=pathlib.Path(__file__).parent;dest=out/'final-ui'
shutil.copyfile(out/'archive_final.py',dest/'archive_final.py')
s=(out/'replay_combined.py').read_text(encoding='utf8')
s=s.replace("c1=here.parent/'C1'","c1=here.parent.parent/'C1'")
s=s.replace("'test/host/settings_manager_host.dart','--reporter'","'test/host/settings_manager_host.dart','test/runtime/composer_overflow_test.dart','--reporter'")
(dest/'replay_combined.py').write_text(s,encoding='utf8')
