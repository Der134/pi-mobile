import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';

import '../../lib/engine_asset_transaction.dart';
import '../../lib/lens_assets.dart';

/// DS2-R1: 真实公开恢复路线（reset）与并发/时序的 Linux-only 探针。
/// Args: v2 tgz, manifest, native so, v1 tgz, v1 manifest
///
/// 覆盖：真实 v1→v2、有效 dest+残留、无 dest+两备份、失败后重置再装、损坏/缺失、
/// 符号链接、用户 canary、同进程准备合并、reset 与 ensure 的串行（不得回收在用 stage）。
void check(bool value, String message) {
  if (!value) throw StateError('CHECK FAILED: $message');
  stdout.writeln('PASS $message');
}

Future<void> refuses(Future<Object?> Function() action, String message,
    {String? contains}) async {
  Object? error;
  try {
    await action();
  } catch (e) {
    error = e;
  }
  check(error != null, message);
  if (contains != null) {
    check(error.toString().contains(contains), '$message (error mentions $contains)');
  }
}

class AbortCommit extends EngineAssetTransaction {
  @override
  Future<void> install(Directory support, String name, List<int> tgz,
          int version, List<String> requiredPaths,
          {void Function(int)? onProgress,
          void Function()? beforeMarker,
          void Function()? beforeCommit,
          void Function(Directory)? validateStage}) =>
      super.install(support, name, tgz, version, requiredPaths,
          onProgress: onProgress,
          beforeMarker: beforeMarker,
          beforeCommit: () => throw StateError('commit fault'),
          validateStage: validateStage);
}

class GatedInstaller extends EngineAssetTransaction {
  GatedInstaller(this.gate);
  final Completer<void> gate;
  final installEntered = Completer<void>();
  int installCalls = 0;
  String? simulatedStage;

  @override
  Future<void> install(Directory support, String name, List<int> tgz,
      int version, List<String> requiredPaths,
      {void Function(int)? onProgress,
      void Function()? beforeMarker,
      void Function()? beforeCommit,
      void Function(Directory)? validateStage}) async {
    installCalls++;
    if (installCalls == 1) {
      // Simulate an in-flight staging tree: reset must not reclaim it while
      // this ensure call is still running.
      simulatedStage = '${support.path}/.$name-staging-codex';
      Directory(simulatedStage!).createSync(recursive: true);
      File('${simulatedStage!}/partial.txt').writeAsStringSync('partial');
    }
    if (!installEntered.isCompleted) installEntered.complete();
    if (installCalls == 1 && !gate.isCompleted) await gate.future;
    return super.install(support, name, tgz, version, requiredPaths,
        onProgress: onProgress,
        beforeMarker: beforeMarker,
        beforeCommit: beforeCommit,
        validateStage: validateStage);
  }
}


Future<void> main(List<String> args) async {
  if (!Platform.isLinux) throw StateError('Linux-only recovery probe');
  if (args.length != 5) {
    throw ArgumentError('need: v2 tgz, manifest, native so, v1 tgz, v1 manifest');
  }
  final archive = File(args[0]).readAsBytesSync();
  final manifestText = File(args[1]).readAsStringSync();
  final manifest = jsonDecode(manifestText) as Map<String, dynamic>;
  final files = (manifest['files'] as Map<String, dynamic>).cast<String, String>();
  final v1Archive = File(args[3]).readAsBytesSync();
  final v1Manifest = File(args[4]).readAsStringSync();
  final root = Directory.systemTemp.createTempSync('ds2r1-reset-');
  final nativeDir = Directory('${root.path}/native')..createSync();
  final native = File(args[2]).copySync('${nativeDir.path}/libast_grep.so');
  final support = Directory('${root.path}/support')..createSync();
  final assetRoot = Directory('${support.path}/${LensAssets.name}');
  final binRoot = Directory('${support.path}/${LensAssets.binName}');
  final canaries = <String, String>{};
  void canary(String rel) {
    final f = File('${support.path}/$rel')
      ..parent.createSync(recursive: true)
      ..writeAsStringSync('user-canary:$rel');
    canaries[rel] = f.readAsStringSync();
  }
  canary('pihome/settings.json');
  canary('pihome/sessions/s1.jsonl');
  canary('.pi-lens/state/canary');
  canary('user-extensions/local.ts');
  Directory('${support.path}/.pipocket-lens-assets-other')
      .createSync(recursive: true);
  File('${support.path}/.pipocket-lens-assets-other/keep.txt')
      .writeAsStringSync('foreign-entry');

  void checkCanaries() {
    for (final entry in canaries.entries) {
      check(
          File('${support.path}/${entry.key}').readAsStringSync() ==
              entry.value,
          'user canary preserved: ${entry.key}');
    }
    check(
        File('${support.path}/.pipocket-lens-assets-other/keep.txt')
                .readAsStringSync() ==
            'foreign-entry',
        'foreign non-lens entry preserved');
  }

  try {
    final assets = LensAssets(EngineAssetTransaction());
    // 1) 真实 v1 -> v2
    await assets.ensure(support, v1Archive, v1Manifest, nativeDir.path);
    final v1Marker = jsonDecode(
        File('${assetRoot.path}/.installed').readAsStringSync()) as Map<String, dynamic>;
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    final v2Marker = jsonDecode(
        File('${assetRoot.path}/.installed').readAsStringSync()) as Map<String, dynamic>;
    check(v1Marker['assetVersion'] != v2Marker['assetVersion'],
        'real v1 to v2 upgrade changed marker version');
    check(
        File('${assetRoot.path}/tools/node_modules/.bin/typescript-language-server')
            .existsSync(),
        'v2 LSP entry present');

    // 2) 有效 dest + 崩溃残留：ensure 自己回收，不需要 reset
    final residueOld =
        Directory('${support.path}/.${LensAssets.name}-old-999-1')
          ..createSync(recursive: true);
    final residueStage =
        Directory('${support.path}/.${LensAssets.name}-staging-999-1')
          ..createSync(recursive: true);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(!residueOld.existsSync() && !residueStage.existsSync(),
        'valid dest + crash residue cleaned by ensure');

    // 3) 损坏/缺失：ensure 按 manifest 修复
    final damagedRel = files.keys.first;
    File('${assetRoot.path}/$damagedRel').writeAsStringSync('damaged');
    File('${assetRoot.path}/tools/node_modules/.bin/typescript-language-server')
        .deleteSync();
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(
        sha256
                .convert(
                    File('${assetRoot.path}/$damagedRel').readAsBytesSync())
                .toString() ==
            files[damagedRel],
        'damaged manifest file repaired byte-exact');
    check(
        File('${assetRoot.path}/tools/node_modules/.bin/typescript-language-server')
            .existsSync(),
        'missing LSP entry repaired');

    // 4) 符号链接/占用：ensure 拒绝；reset 后可以重新安装
    assetRoot.deleteSync(recursive: true);
    Link(assetRoot.path).createSync(support.path);
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'managed dir symlink refused');
    await assets.reset(support);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Directory(assetRoot.path).existsSync(),
        'reset recovered managed-dir symlink and reinstalled');
    binRoot.deleteSync(recursive: true);
    Link(binRoot.path).createSync(support.path);
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'tool dir symlink refused');
    await assets.reset(support);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Link('${binRoot.path}/ast-grep').targetSync() == native.path,
        'reset recovered tool-dir symlink and rebuilt native link');
    File('${binRoot.path}/sg')
      ..deleteSync()
      ..writeAsStringSync('occupied');
    await refuses(() => assets.ensure(support, archive, manifestText, nativeDir.path),
        'occupied tool entry refused');
    await assets.reset(support);
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    check(Link('${binRoot.path}/sg').targetSync() == native.path,
        'reset recovered occupied tool entry');
    checkCanaries();

    // 5) P1：无 dest + 两份旧备份 -> ensure 仍拒绝；reset 后必须能重装
    assetRoot.deleteSync(recursive: true);
    final backupA = Directory('${support.path}/.${LensAssets.name}-old-A')
      ..createSync(recursive: true);
    final backupB = Directory('${support.path}/.${LensAssets.name}-old-B')
      ..createSync(recursive: true);
    File('${backupA.path}/owned-canary').writeAsStringSync('A');
    File('${backupB.path}/owned-canary').writeAsStringSync('B');
    await refuses(
        () => assets.ensure(support, archive, manifestText, nativeDir.path),
        'ambiguous two-backup + missing dest still refuses',
        contains: '旧资产恢复状态不明');
    final quarantine = await assets.reset(support);
    check(quarantine.existsSync(), 'reset created quarantine directory');
    check(
        Directory('${quarantine.path}/.${LensAssets.name}-old-A').existsSync() &&
            Directory('${quarantine.path}/.${LensAssets.name}-old-B').existsSync(),
        'reset quarantined both old trees instead of deleting them');
    check(!backupA.existsSync() && !backupB.existsSync(),
        'old trees no longer block the install path');
    checkCanaries();
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    final reinstalled = jsonDecode(
        File('${assetRoot.path}/.installed').readAsStringSync()) as Map<String, dynamic>;
    check(reinstalled['assetVersion'] == manifest['version'],
        'lens reinstalled after reset (marker version)');
    check('${reinstalled['files']}' == '${files.length}',
        'lens reinstall file count matches manifest');
    checkCanaries();

    // 6) 失败安装 -> reset -> 重装
    final abort = LensAssets(AbortCommit());
    await refuses(() => abort.ensure(support, v1Archive, v1Manifest, nativeDir.path),
        'failed commit refused (old tree preserved)');
    check(
        jsonDecode(File('${assetRoot.path}/.installed').readAsStringSync())[
                'assetVersion'] ==
            manifest['version'],
        'failed commit kept previous active tree');
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    checkCanaries();

    // 7) 同进程准备合并：并发 ensure 只安装一次
    final support2 = Directory('${root.path}/support2')..createSync();
    final mergeGate = Completer<void>();
    final mergeInstaller = GatedInstaller(mergeGate);
    final mergeAssets = LensAssets(mergeInstaller);
    final first =
        mergeAssets.ensure(support2, archive, manifestText, nativeDir.path);
    final second =
        mergeAssets.ensure(support2, archive, manifestText, nativeDir.path);
    await mergeInstaller.installEntered.future;
    mergeGate.complete();
    final results = await Future.wait([first, second]);
    check(mergeInstaller.installCalls == 1,
        'concurrent ensure calls merged into one install');
    check(results[0].root == results[1].root,
        'concurrent ensure returned the same managed root');

    // 8) reset 与 ensure 串行：安装中不得回收 stage；reset 在 ensure 之后执行
    final support3 = Directory('${root.path}/support3')..createSync();
    final raceGate = Completer<void>();
    final raceInstaller = GatedInstaller(raceGate);
    final raceEnsure = LensAssets(raceInstaller);
    final raceReset = LensAssets(EngineAssetTransaction());
    final ensureFuture =
        raceEnsure.ensure(support3, archive, manifestText, nativeDir.path);
    await raceInstaller.installEntered.future;
    final duringReset = raceReset.reset(support3);
    var resetRanDuringInstall = false;
    await Future<void>.delayed(const Duration(milliseconds: 100));
    if (Directory(support3.path).listSync().any((e) =>
        e.path
            .split(Platform.pathSeparator)
            .last
            .startsWith('asset-quarantine-'))) {
      resetRanDuringInstall = true;
    }
    final liveStages = Directory(support3.path).listSync().where((e) => e.path
        .split(Platform.pathSeparator)
        .last
        .startsWith('.${LensAssets.name}-staging-')).toList();
    check(!resetRanDuringInstall,
        'reset waits for in-flight ensure (no interleaved quarantine)');
    check(liveStages.isNotEmpty, 'in-flight staging dir is not reclaimed by reset');
    check(raceInstaller.simulatedStage != null &&
            Directory(raceInstaller.simulatedStage!).existsSync(),
        'in-flight staging dir still exists while ensure is blocked');
    raceGate.complete();
    await ensureFuture;
    await duringReset;
    final quarantines = Directory(support3.path).listSync().where((e) => e.path
        .split(Platform.pathSeparator)
        .last
        .startsWith('asset-quarantine-')).toList();
    check(quarantines.isNotEmpty, 'reset executed after ensure completed');
    check(!Directory('${support3.path}/${LensAssets.name}').existsSync(),
        'reset-after-ensure leaves a clean reinstall state');
    await LensAssets(EngineAssetTransaction())
        .ensure(support3, archive, manifestText, nativeDir.path);
    check(File('${support3.path}/${LensAssets.name}/.installed').existsSync(),
        'lens reinstall succeeds after serialized reset');

    // 9) reset 前后用户目录完全不变
    checkCanaries();
    await assets.reset(support);
    checkCanaries();
    await assets.ensure(support, archive, manifestText, nativeDir.path);
    checkCanaries();
    stdout.writeln('DONE ds2-r1 reset/recovery probe');
  } finally {
    root.deleteSync(recursive: true);
  }
}
