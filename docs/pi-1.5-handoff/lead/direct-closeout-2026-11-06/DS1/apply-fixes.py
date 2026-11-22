from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
APP=WORK/'repo/app'
def replace(path,old,new):
    b=path.read_bytes();eol='\r\n' if b'\r\n' in b else '\n'
    old=old.replace('\n',eol).encode();new=new.replace('\n',eol).encode()
    assert b.count(old)==1,str(path)
    path.write_bytes(b.replace(old,new))
setup=APP/'lib/engine_setup.dart'
replace(setup,"import 'settings_merge.dart';","import 'settings_manager.dart';")
replace(setup,"        exists('pi-apk') ||\n        exists('npm'))", "        exists('pi-apk') ||\n        exists('npm') ||\n        exists('pihome/settings.json.lock'))")
replace(setup,"        if (name.startsWith('.engine-assets-') ||", "        if (name.startsWith('asset-quarantine-') ||\n            name.startsWith('.engine-assets-') ||")
replace(setup,"    await _ensurePiHome();\n    final pi = await rootBundle.load(_tgzAsset);", "    final pi = await rootBundle.load(_tgzAsset);")
replace(setup,"        onPiProgress: onProgress);", "        onPiProgress: onProgress);\n    await _ensurePiHome();")
old="""    final settings = File('${home.path}/settings.json');
    if (!settings.existsSync()) {
      final s = await rootBundle.loadString('assets/engine/settings.json');
      await settings.writeAsString(s, flush: true);
      return;
    }
    // ISSUE-074/A2 一次性迁移：老设备里的旧出厂对（deepseek/deepseek-v4-flash）
    // 逐字清除，使「不设默认模型」对新老装机一致；用户改过的值一律不动。
    // 解析失败（手改坏 JSON）则跳过，不碰文件。
    try {
      final cur = jsonDecode(await settings.readAsString());
      if (cur is Map<String, dynamic> && isLegacyFactoryDefault(cur)) {
        cur.remove('defaultProvider');
        cur.remove('defaultModel');
        await settings.writeAsString(jsonEncode(cur), flush: true);
      }
    } catch (_) {}"""
replace(setup,old,"""    final seed = await rootBundle.loadString('assets/engine/settings.json');
    await SettingsManager.instance.ensureInitialSettings(seed);""")
manager=APP/'lib/settings_manager.dart'
anchor='  // ---------- 通用键值读写（ISSUE-013 设置页） ----------'
insert="""  /// 首次设置种子及旧出厂模型迁移；与 pi/powerline 在同一共同锁内判断和提交。
  Future<void> ensureInitialSettings(String seed) async {
    final file = File('${(await EngineSetup.piHome()).path}/settings.json');
    await _svc.settingsTransaction(file, (text) {
      if (text == null) return seed;
      Object? current;
      try { current = jsonDecode(text); }
      on FormatException { return null; }
      if (current is! Map<String, dynamic> || !isLegacyFactoryDefault(current)) {
        return null;
      }
      current.remove('defaultProvider');
      current.remove('defaultModel');
      return jsonEncode(current);
    });
  }

"""
replace(manager,anchor,insert+anchor)
print(json.dumps({'files':['app/lib/engine_setup.dart','app/lib/settings_manager.dart'],'applied':True}))
