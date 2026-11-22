from run import *
p=ROOT/'baseline/app/test/settings_manager_host_test.dart';shutil.copyfile(p,OUT/'tests/history/settings_manager_host_v2.dart');s=p.read_text(encoding='utf-8');s=s.replace("final project=Directory('${paths.path}/project/.pi')..createSync(recursive:true);", "final project=Directory('${paths.path}/project/.pi')..createSync(recursive:true);\n      final originalCwd=Directory.current.path;Directory.current=project.parent;addTearDown(()=>Directory.current=originalCwd);")
s=s.replace("'projectFilesUnchanged':true", "'cwd':Directory.current.path,'projectFilesUnchanged':true")
s=s.replace("await manager.setValue('temperature',null);", "await Future.wait([manager.setValue('concurrentA',1),manager.setNested('compaction','concurrentB',2)]);await capture('concurrent-settings');expect(await manager.getValue('concurrentA'),1);expect((await manager.readSettings())['compaction']['concurrentB'],2);\n      await manager.setValue('temperature',null);")
p.write_text(s,encoding='utf-8')
s=(ROOT/'settings-full-v2.py').read_text(encoding='utf-8').replace('full-v2','full-v3').replace('manager-v2','manager-v3');(ROOT/'settings-full-v3.py').write_text(s,encoding='utf-8')
