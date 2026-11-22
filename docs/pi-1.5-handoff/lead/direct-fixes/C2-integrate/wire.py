from pathlib import Path
import shutil

out = Path(__file__).parent
root = Path('C:/Users/12648/AppData/Local/Temp/pipocket-c2-deploy-7nouevqn/repo/app')
shutil.copyfile(out/'lens_assets.dart', root/'lib/lens_assets.dart')

def edit(name, before, after):
    path = root/name
    raw = path.read_bytes()
    old = before.replace('\n', '\r\n').encode()
    new = after.replace('\n', '\r\n').encode()
    assert raw.count(old) == 1, (name, raw.count(old), before)
    path.write_bytes(raw.replace(old,new))

edit('lib/engine_setup.dart', "import 'asset_quarantine.dart';", "import 'asset_quarantine.dart';\nimport 'lens_assets.dart';")
edit('lib/engine_setup.dart', '  static final _installer = EngineAssetTransaction();', '''  static final _installer = EngineAssetTransaction();
  static Future<LensRuntime>? _lensEnsure;

  static Future<LensRuntime> ensureLens(String nativeDir) =>
      _lensEnsure ??= _prepareLens(nativeDir).whenComplete(() => _lensEnsure = null);

  static Future<LensRuntime> _prepareLens(String nativeDir) async {
    final support = await supportDir();
    final data = await rootBundle.load('assets/engine/lens-assets.tgz');
    final manifest = await rootBundle.loadString('assets/engine/lens-assets-manifest.json');
    return LensAssets(_installer).ensure(support, data.buffer.asUint8List(), manifest, nativeDir);
  }''')
edit('lib/engine_runtime_deps.dart', "import 'engine_setup.dart';", "import 'engine_setup.dart';\nimport 'lens_assets.dart';")
edit('lib/engine_runtime_deps.dart', '  Future<void> ensureLibs() => EngineSetup.ensureLibs();', '''  Future<void> ensureLibs() => EngineSetup.ensureLibs();
  Future<LensRuntime?> ensureLens(String nativeDir) async =>
      Platform.isAndroid ? await EngineSetup.ensureLens(nativeDir) : null;''')
edit('lib/engine_service.dart', '      await _prepare(attempt, startupIo.ensureLibs());', '''      await _prepare(attempt, startupIo.ensureLibs());
      final lens = await _prepare(attempt, startupIo.ensureLens(nativeDir));''')
edit('lib/engine_service.dart', "            e.key.toString(): e.value.toString(),\n        });", """            e.key.toString(): e.value.toString(),
          if (lens != null) ...{
            ...lens.environment,
            'PATH': '${lens.bin}:$nodeShimDir:${((extra['env'] as Map?) ?? const {})['PATH'] ?? Platform.environment['PATH'] ?? ''}',
          },
        });""")
edit('lib/engine_service.dart', '      final support = await EngineSetup.supportDir();\n      final supportPath = support.path;', '      final support = await startupIo.supportDir();\n      final supportPath = support.path;')
edit('lib/engine_service.dart', "final cli = _supportPath == supportPath && _cliPath != null ? File(_cliPath!) : await EngineSetup.piCli();", "final cli = _supportPath == supportPath && _cliPath != null ? File(_cliPath!) : await startupIo.piCli();")
edit('lib/engine_service.dart', "      trace.add('nodeShim=\"$shimDir\"');", "      trace.add('nodeShim=\"$shimDir\"');\n      final lens = await startupIo.ensureLens(nativeDir);")
edit('lib/engine_service.dart', "          'PATH': '$shimDir:${Platform.environment['PATH'] ?? ''}',", "          'PATH': '${lens == null ? '' : '${lens.bin}:'}$shimDir:${Platform.environment['PATH'] ?? ''}',\n          ...?lens?.environment,")
print('wired isolated App source')
