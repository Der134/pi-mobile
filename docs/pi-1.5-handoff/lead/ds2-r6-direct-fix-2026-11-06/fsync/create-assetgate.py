from pathlib import Path
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))/'assetgate/app/lib'

def edit(name,changes):
    p=root/name
    b=p.read_bytes()
    eol=b'\r\n' if b'\r\n' in b else b'\n'
    s=b.replace(b'\r\n',b'\n').decode('utf-8')
    for old,new in changes:
        if s.count(old)!=1: raise RuntimeError(f'{name}: expected one anchor, got {s.count(old)}: {old[:70]!r}')
        s=s.replace(old,new)
    p.write_bytes(s.encode('utf-8').replace(b'\n',eol))

edit('engine_runtime_deps.dart',[(
"  Future<void> prepareSettingsRuntime() => EngineSetup.prepareSettingsRuntime();",
"""  Future<void> prepareSettingsRuntime() => EngineSetup.prepareSettingsRuntime();
  Future<void> installEngineAssets({bool force = false, void Function(int)? onProgress}) =>
      EngineSetup.extractPi(force: force, onProgress: onProgress);
  Future<int> resetEngineAssets({void Function(int)? onProgress}) =>
      EngineSetup.resetEngineAssets(onProgress: onProgress);""")])

gate="""  bool _assetMutation = false;
  int _pendingStarts = 0;
  int _assetReaders = 0;
  bool _assetProcessUnknown = false;
  final _assetProcesses = <Future<void>>{};

  Future<T> withAssetRead<T>(Future<T> Function() operation) {
    if (_assetMutation) return Future.error(const RpcException('引擎资产操作正在进行'));
    _assetReaders++;
    final result = Future<T>.sync(operation);
    return result.whenComplete(() { _assetReaders--; availabilityVersion.value++; });
  }

  void _trackAssetProcess(Future<dynamic> exit) {
    late final Future<void> tracked;
    tracked = exit.then<void>((_) {}, onError: (Object _, StackTrace _) {
      _assetProcessUnknown = true;
    }).whenComplete(() { _assetProcesses.remove(tracked); availabilityVersion.value++; });
    _assetProcesses.add(tracked);
  }

  Future<T> _withAssetMutation<T>(Future<T> Function() operation) {
    if (_assetMutation) return Future.error(const RpcException('引擎资产操作正在进行'));
    if (_pendingStarts != 0 || status.value != EngineStatus.stopped ||
        _current != null || _stopping != null || _preparations.isNotEmpty ||
        _spawns.isNotEmpty || _orphans.isNotEmpty || _assetReaders != 0 ||
        _assetProcesses.isNotEmpty || _assetProcessUnknown) {
      return Future.error(const RpcException('请先停止引擎并等待资产使用结束'));
    }
    _assetMutation = true;
    availabilityVersion.value++;
    final work = _enqueue(() async {
      if (status.value != EngineStatus.stopped || _current != null || _stopping != null ||
          _preparations.isNotEmpty || _spawns.isNotEmpty || _orphans.isNotEmpty ||
          _assetReaders != 0 || _assetProcesses.isNotEmpty || _assetProcessUnknown) {
        throw const RpcException('请先停止引擎并等待资产使用结束');
      }
      return operation();
    });
    return work.whenComplete(() { _assetMutation = false; availabilityVersion.value++; });
  }

  Future<void> installEngineAssets({bool force = false, void Function(int)? onProgress}) =>
      _withAssetMutation(() => startupIo.installEngineAssets(force: force, onProgress: onProgress));
  Future<int> resetEngineAssets({void Function(int)? onProgress}) =>
      _withAssetMutation(() => startupIo.resetEngineAssets(onProgress: onProgress));

"""
edit('engine_service.dart',[
("  bool get isBusy => status.value == EngineStatus.starting ||",gate+"  bool get isBusy => _assetMutation || _pendingStarts != 0 || status.value == EngineStatus.starting ||"),
("      final s = await EngineSetup.assetsStatus();\n      assetsReady.value = s.installed;", "      final s = await withAssetRead(EngineSetup.assetsStatus);\n      assetsReady.value = s.installed;"),
("      final s = await EngineSetup.assetsStatus();\n      assetsNeedsUpdate.value = s.needsUpdate;", "      final s = await withAssetRead(EngineSetup.assetsStatus);\n      assetsNeedsUpdate.value = s.needsUpdate;"),
("    final st = await EngineSetup.assetsStatus();", "    final st = await withAssetRead(EngineSetup.assetsStatus);"),
("  Future<void> start({bool userInitiated = true}) {\n    final intent = _stopIntent;", "  Future<void> start({bool userInitiated = true}) {\n    if (_assetMutation) return Future.error(const RpcException('引擎资产操作正在进行'));\n    final intent = _stopIntent;"),
("    return _enqueue(() async {\n      if (saving != null) await _bounded(saving, const Duration(seconds: 1));\n      await _startInternal(intent, saving == null ? cwd : cwdOverride, userInitiated);\n    });", "    _pendingStarts++;\n    return _enqueue(() async {\n      if (saving != null) await _bounded(saving, const Duration(seconds: 1));\n      await _startInternal(intent, saving == null ? cwd : cwdOverride, userInitiated);\n    }).whenComplete(() { _pendingStarts--; availabilityVersion.value++; });"),
("  Future<void> _startInternal(int intent, String? cwd, bool userInitiated) async {\n    final saving", "  Future<void> _startInternal(int intent, String? cwd, bool userInitiated) async {\n    if (_assetMutation) throw const RpcException('引擎资产操作正在进行');\n    final saving"),
("  Future<void> stop() {\n    pendingForegroundResume = false;", "  Future<void> stop() {\n    if (_assetMutation) return Future.error(const RpcException('引擎资产操作正在进行'));\n    pendingForegroundResume = false;"),
("  Future<void> restart({({int? generationId, int stopIntent})? expected,\n      String? spawnCwd}) async {", "  Future<void> restart({({int? generationId, int stopIntent})? expected,\n      String? spawnCwd}) async {\n    if (_assetMutation) throw const RpcException('引擎资产操作正在进行');"),
("        await startupIo.prepareSettingsRuntime();", "        await _withAssetMutation(startupIo.prepareSettingsRuntime);"),
("  Future<void> _lockedSettingsWrite(\n      File file, String? Function(String? text) change) async {", "  Future<void> _lockedSettingsWrite(\n      File file, String? Function(String? text) change) =>\n      withAssetRead(() => _lockedSettingsWriteImpl(file, change));\n\n  Future<void> _lockedSettingsWriteImpl(\n      File file, String? Function(String? text) change) async {"),
("    await runLockedSettingsTransaction(helper, change);", "    _trackAssetProcess(helper.exitCode);\n    await runLockedSettingsTransaction(helper, change);"),
("  Future<int> runCli(\n    List<String> args, {\n    Duration timeout = const Duration(minutes: 3),\n    void Function(String line)? onLine,\n    String? workdir,\n  }) async {", """  Future<int> runCli(
    List<String> args, {
    Duration timeout = const Duration(minutes: 3),
    void Function(String line)? onLine,
    String? workdir,
  }) => withAssetRead(() => _runCli(args, timeout: timeout, onLine: onLine, workdir: workdir));

  Future<int> _runCli(
    List<String> args, {
    required Duration timeout,
    void Function(String line)? onLine,
    String? workdir,
  }) async {"""),
("      // 两个流都按行读取；stderr 加前缀以便与 stdout 区分", "      _trackAssetProcess(p.exitCode);\n      // 两个流都按行读取；stderr 加前缀以便与 stdout 区分"),
("  Future<Map<String, String?>> piVersion() async {", "  Future<Map<String, String?>> piVersion() async {\n    try { return await withAssetRead(_piVersion); }\n    on RpcException catch (e) { return {'version': null, 'error': e.message}; }\n  }\n\n  Future<Map<String, String?>> _piVersion() async {"),
("      final r = await Process.run(\n        ctx.node,\n        [ctx.cli, '--version'],\n        workingDirectory: ctx.cwd,\n        environment: {...ctx.env, 'NODE_OPTIONS': ?heapNodeOptions},\n      ).timeout(const Duration(seconds: 20));\n      final out = '${r.stdout}'.trim();\n      if (r.exitCode != 0 || out.isEmpty) {\n        final err = '${r.stderr}'.trim();\n        return {'version': null, 'error': '退出码 ${r.exitCode}${err.isEmpty ? '' : ' · $err'}'};", "      final process = await Process.start(\n        ctx.node,\n        [ctx.cli, '--version'],\n        workingDirectory: ctx.cwd,\n        environment: {...ctx.env, 'NODE_OPTIONS': ?heapNodeOptions},\n      );\n      _trackAssetProcess(process.exitCode);\n      final result = await Future.wait<dynamic>([\n        process.exitCode,\n        process.stdout.transform(systemEncoding.decoder).join(),\n        process.stderr.transform(systemEncoding.decoder).join(),\n      ]).timeout(const Duration(seconds: 20));\n      final code = result[0] as int;\n      final out = (result[1] as String).trim();\n      if (code != 0 || out.isEmpty) {\n        final err = (result[2] as String).trim();\n        return {'version': null, 'error': '退出码 $code${err.isEmpty ? '' : ' · $err'}'};")])

edit('ui/engine_page.dart',[
("      await EngineSetup.extractPi(\n        force: force,", "      await _svc.installEngineAssets(\n        force: force,"),
("      final quarantineBytes = await EngineSetup.resetEngineAssets(onProgress: (n) {", "      final quarantineBytes = await _svc.resetEngineAssets(onProgress: (n) {"),
("                    await probe.run();\n                    if (mounted) setState(() => probeRunning = false);", "                    try {\n                      await EngineService.instance.withAssetRead(probe.run);\n                    } catch (e) {\n                      probe.log.add('自检失败：$e');\n                    } finally {\n                      if (mounted) setState(() => probeRunning = false);\n                    }")])
print('isolated asset lifecycle candidate prepared')
