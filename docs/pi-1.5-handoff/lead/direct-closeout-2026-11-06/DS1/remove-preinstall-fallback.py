from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
WORK=Path(json.loads((OUT/'TEMP.json').read_text(encoding='utf8'))['root'])
APP=WORK/'repo/app'
def edit(path,old,new):
    b=path.read_bytes();eol='\r\n' if b'\r\n' in b else '\n'
    a=old.replace('\n',eol).encode();c=new.replace('\n',eol).encode()
    assert b.count(a)==1,str(path)
    path.write_bytes(b.replace(a,c))
setup=APP/'lib/engine_setup.dart'
edit(setup,"""  static Future<void> extractPi({void Function(int)? onProgress, bool force = false}) async {
    final support = await supportDir();""", """  static Future<void> extractPi({void Function(int)? onProgress, bool force = false}) async {
    await _extractRuntimeAssets(onProgress: onProgress, force: force);
    await _ensurePiHome();
  }

  /// 设置首存只准备共同锁依赖，不初始化配置，也不启动常驻引擎。
  static Future<void> prepareSettingsRuntime() => _extractRuntimeAssets();

  static Future<void> _extractRuntimeAssets({void Function(int)? onProgress, bool force = false}) async {
    final support = await supportDir();""")
edit(setup,"""    if (!force && _installer.isBundleInstalled(support, want, piVersion, _piRequired, _npmRequired)) {
      await _ensurePiHome();
      onProgress?.call(-1); // -1 = 已安装""", """    if (!force && _installer.isBundleInstalled(support, want, piVersion, _piRequired, _npmRequired)) {
      onProgress?.call(-1); // -1 = 已安装""")
edit(setup,"""        onPiProgress: onProgress);
    await _ensurePiHome();
  }""", """        onPiProgress: onProgress);
  }""")
edit(setup,"""/// 仅当该 support 目录里没有任何运行资产（无 marker、无 pi-apk/npm、无安装残留）时抛出：
/// 没有 pi-apk 就没有 proper-lockfile，也没有可达的旧 pi/powerline 写者，因此
/// “安装前设置保存”才有可复核的无第二写者论据。已有的资产即使版本不匹配/不完整/
/// 清单不可读，一律抛 [EngineAssetsUnusableException]，不得归入本类型。""", """/// support 未检出当前或隔离运行资产时抛出；设置首存仍须先准备依赖并取得共同锁。
/// 已有的资产即使版本不匹配/不完整/清单不可读，一律抛
/// [EngineAssetsUnusableException]，不得归入本类型。""")
edit(setup,"  /// - 从未有过任何运行资产 → [EngineAssetsNotInstalledException]（可证无第二写者）。", "  /// - 未检出运行资产 → [EngineAssetsNotInstalledException]（保存前须准备共同锁依赖）。")
edit(setup,"  /// 该 support 是否曾经解出过任何引擎运行资产（含安装残留）。", "  /// 该 support 是否仍含运行资产、隔离/安装残留或设置共同锁。")
runtime=APP/'lib/engine_runtime_deps.dart'
edit(runtime,"  Future<File> piCli() => EngineSetup.piCli();", "  Future<File> piCli() => EngineSetup.piCli();\n  Future<void> prepareSettingsRuntime() => EngineSetup.prepareSettingsRuntime();")
service=APP/'lib/engine_service.dart'
b=service.read_bytes();eol='\r\n' if b'\r\n' in b else '\n';text=b.decode()
start=text.index('  /// DS1-R1：settings.json 的跨进程共同锁事务')
end=text.index('  /// 沙盒内一次性执行 pi CLI',start)
new="""  /// settings.json 的读改写一律与 pi/powerline 使用同一 proper-lockfile。
  /// 首装前先准备 APK 内运行资产以提供锁依赖，不启动常驻引擎；准备或锁失败均不写入。
  Future<void> settingsTransaction(
      File file, String? Function(String? text) change) async {
    final override = settingsTransactionOverride ?? debugSettingsTransactionOverride;
    if (override != null) return override(file, change);
    try {
      try {
        await _lockedSettingsWrite(file, change);
      } on EngineAssetsNotInstalledException {
        await startupIo.prepareSettingsRuntime();
        await _lockedSettingsWrite(file, change);
      }
    } on SettingsFileInvalidUtf8Exception {
      ConfigStore.rejectCorrupt(file);
    } on EngineAssetsUnusableException catch (e) {
      throw RpcException(e.toString());
    }
  }

  Future<void> _lockedSettingsWrite(
      File file, String? Function(String? text) change) async {
    final ctx = await _cliContext();
    final helper = await Process.start(
      ctx.node,
      ['-e', settingsLockProgram, ctx.cli, file.absolute.path],
      workingDirectory: ctx.cwd,
      environment: ctx.env,
    );
    await runLockedSettingsTransaction(helper, change);
  }

""".replace('\n',eol)
service.write_bytes((text[:start]+new+text[end:]).encode())
edit(service,"""      // 安装前保存需要区分“从未安装”（可证无第二写者）与“已有资产但不可用”；
      // 前者保留类型直接上抛，后者也保留类型（不按路径/环境错误包装），
      // 由 settingsTransaction 明确拒绝无锁写。""", """      // 未安装时由 settingsTransaction 准备锁依赖；不可用时保留分类并拒绝写入。""")
print(json.dumps({'files':['engine_setup.dart','engine_service.dart','engine_runtime_deps.dart'],'bareWriteFallbackRemoved':True}))
