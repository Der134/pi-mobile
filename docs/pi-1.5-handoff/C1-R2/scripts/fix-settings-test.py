from run import *
p=ROOT/'baseline/app/test/settings_manager_host_test.dart';(OUT/'tests/history').mkdir(parents=True,exist_ok=True);shutil.copyfile(p,OUT/'tests/history/settings_manager_host_v1.dart');s=p.read_text(encoding='utf-8-sig').replace("f.path.startsWith('${file.path}.corrupt-')","f.uri.pathSegments.last.startsWith('$filename.corrupt-')");p.write_text(s,encoding='utf-8')
s=(ROOT/'settings-full-v1.py').read_text(encoding='utf-8-sig').replace('full-v1','full-v2').replace('manager-v1','manager-v2');(ROOT/'settings-full-v2.py').write_text(s,encoding='utf-8')
