import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_asset_transaction.dart';
import 'package:pipocket/engine_runtime_deps.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/engine_setup.dart';

// DS1-R2 反例回归（真实边界）：
// - 真实 EngineSetup.piCli / 真实 EngineService.settingsTransaction / 真实 EngineService.start；
// - 真实旧 pi 1.5.0 FileSettingsStorage（W3 归档）作为外部 holder，持锁期间观察原字节；
// - path_provider / nativeLibraryDir / APK manifest 是明确假平台边界（host 环境限制）；
// - 每个 case 独占目录与独立 holder 时序，flag/lock 不复用。
// 需要 env：DS1R2_ROOT（cases.json 所在根）、DS1R2_NODE（node.exe 绝对路径）。
// 判据来自 leader 复审：已有资产（版本不匹配/坏 manifest/缺 marker/不完整）不得成为
// “无第二写者”的证明；持锁路径不得裸写、不得释放别人锁、不得丢字段。

class Paths extends PathProviderPlatform {
  Paths(this.path);
  final String path;
  @override
  Future<String?> getApplicationSupportPath() async => path;
}

class Native extends EnginePlatform {
  Native(this.path);
  final String path;
  @override
  Future<String> nativeLibraryDir() async => path;
}

const piRequired = [
  'dist/bundle/cli.js', 'dist/core/agent-session.js',
  'dist/modes/rpc/rpc-mode.js', 'package.json',
  'node_modules/jiti/package.json',
];
const npmRequired = ['bin/npm-cli.js', 'lib/cli.js', 'package.json'];

Future<void> until(bool Function() predicate, Duration timeout) async {
  final deadline = DateTime.now().add(timeout);
  while (!predicate() && DateTime.now().isBefore(deadline)) {
    await Future<void>.delayed(const Duration(milliseconds: 10));
  }
}

String? typeName(Object? error) => error?.runtimeType.toString();

Map<String, dynamic>? tryDecode(String text) {
  try {
    final value = jsonDecode(text);
    return value is Map<String, dynamic> ? value : null;
  } catch (_) {
    return null;
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final rootPath = Platform.environment['DS1R2_ROOT']!;
  final node = Platform.environment['DS1R2_NODE']!;
  final config =
      jsonDecode(File('$rootPath/cases.json').readAsStringSync())
          as Map<String, dynamic>;
  final piVersion = config['piVersion'] as String;
  final cases = (config['cases'] as List).cast<Map<String, dynamic>>();
  final checks = Directory('$rootPath/checks')..createSync(recursive: true);
  final messenger =
      TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger;
  final originalPaths = PathProviderPlatform.instance;
  String? manifest;

  messenger.setMockMessageHandler('flutter/assets', (data) async {
    final key =
        utf8.decode(data!.buffer.asUint8List(data.offsetInBytes, data.lengthInBytes));
    if (key == 'assets/engine/pi.tgz' || key == 'assets/engine/npm.tgz') {
      final bytes = File(key).readAsBytesSync();
      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);
    }
    if (key.startsWith('assets/engine/') && key.contains('.so')) {
      final bytes = File(key).readAsBytesSync();
      return ByteData.view(bytes.buffer, bytes.offsetInBytes, bytes.lengthInBytes);
    }
    if (key != 'assets/engine/engine_manifest.json') return null;
    final text = manifest;
    if (text == null) return null;
    final bytes = Uint8List.fromList(utf8.encode(text));
    return ByteData.view(bytes.buffer);
  });

  tearDownAll(() {
    messenger.setMockMessageHandler('flutter/assets', null);
    PathProviderPlatform.instance = originalPaths;
  });

  void setManifest(String text) {
    manifest = text;
    (rootBundle as CachingAssetBundle)
        .evict('assets/engine/engine_manifest.json');
  }

  void writeProof(String name, Map<String, Object?> proof) {
    File('${checks.path}/case-$name.json').writeAsStringSync(jsonEncode(proof));
  }

  Future<Map<String, Object?>> runHeld(Map<String, dynamic> c) async {
    final name = c['name'] as String;
    final caseDir = c['dir'] as String;
    final support = Directory(c['support'] as String);
    final settings = File(c['settings'] as String);
    final lockDir = Directory('${settings.path}.lock');
    final flag = File('$caseDir/held.flag');
    if (flag.existsSync()) flag.deleteSync();
    setManifest(c['manifest'] as String);
    PathProviderPlatform.instance = Paths(support.path);

    final proof = <String, Object?>{
      'case': name,
      'scope': 'actual EngineSetup.piCli + actual EngineService.settingsTransaction; '
          'real old pi FileSettingsStorage holder; fake path/native/manifest host boundary',
      'support': support.path,
      'settings': settings.path,
      'manifest': manifest,
      'beforeLock': settings.readAsStringSync(),
    };

    final holder = await Process.start(node, [
      '$rootPath/holder.mjs',
      '${support.path}/pi-apk/dist/core/settings-manager.js',
      settings.path,
      flag.path,
      '3000',
    ], workingDirectory: caseDir);
    final holderOut = holder.stdout.drain<void>();
    final holderErr = holder.stderr.transform(utf8.decoder).join();
    var holderExited = false;
    final exitFuture = holder.exitCode.then((code) {
      holderExited = true;
      return code;
    });
    try {
      await until(() => flag.existsSync(), const Duration(seconds: 8));
      proof['holderFlagSeen'] = flag.existsSync();
      proof['lockPresentBefore'] = lockDir.existsSync();
      final before = settings.readAsStringSync();
      proof['before'] = before;
      proof['holderAliveBeforeApp'] = !holderExited;

      Object? piError;
      try {
        await EngineSetup.piCli();
      } catch (e) {
        piError = e;
      }
      proof['piErrorType'] = typeName(piError);
      proof['piError'] = piError?.toString();

      final service = EngineService(platform: Native('$rootPath/native'));
      Object? saveError;
      try {
        await service.settingsTransaction(settings, (text) {
          final value = jsonDecode(text!) as Map<String, dynamic>;
          value['appProbe'] = 1;
          return jsonEncode(value);
        });
      } catch (e) {
        saveError = e;
      }
      final lockDuring = lockDir.existsSync();
      final holderAliveDuring = !holderExited;
      final during = settings.readAsStringSync();
      proof['saveError'] = saveError?.toString();
      proof['saveFailed'] = saveError != null;
      proof['lockPresentDuring'] = lockDuring;
      proof['holderAliveDuring'] = holderAliveDuring;
      proof['duringLock'] = during;
      proof['bytesUnchangedDuringLock'] = during == before;
      proof['unlockedWriteObserved'] =
          lockDuring && (tryDecode(during)?['appProbe'] == 1);

      // 版本/完整性失败时 start() 必须明确失败，不得假报 running。
      Object? startError;
      try {
        await service.start(userInitiated: true);
      } catch (e) {
        startError = e;
      }
      proof['startError'] = startError?.toString();
      proof['startStatus'] = service.status.value.name;
      proof['lastError'] = service.lastError.value;

      final exit = await exitFuture.timeout(const Duration(seconds: 20));
      await holderOut;
      final holderStderr =
          await holderErr.timeout(const Duration(seconds: 5));
      final after = settings.readAsStringSync();
      final afterMap = tryDecode(after);
      proof['oldPiExit'] = exit;
      proof['oldPiStderr'] = holderStderr;
      proof['afterPiCommit'] = after;
      proof['afterPiCommitKeepsRealField'] = afterMap?['realPiWriter'] == 1;
      proof['afterPiCommitHasAppField'] = afterMap?['appProbe'] != null;
      proof['appFieldLostAfterPiCommit'] =
          proof['unlockedWriteObserved'] == true && afterMap?['appProbe'] == null;
      proof['lockReleasedAfterHolder'] = !lockDir.existsSync();

      // 恢复：修复该 case 的资产缺陷后，App 应在真实共同锁内保存且保留双方字段。
      final repairManifest = c['repairManifest'] as String?;
      if (repairManifest != null) setManifest(repairManifest);
      final repair = c['repair'] as String?;
      if (repair == 'marker-missing') {
        File('${support.path}/.engine-assets-active.json').writeAsStringSync(
            File('$rootPath/pristine/marker-valid.json').readAsStringSync());
      }
      if (repair == 'jiti') {
        final dst = File('${support.path}/pi-apk/node_modules/jiti/package.json');
        dst.parent.createSync(recursive: true);
        dst.writeAsBytesSync(
            File('$caseDir/jiti-restore.json').readAsBytesSync());
      }
      proof['installedAfterRepair'] = EngineAssetTransaction().isBundleInstalled(
          support, 13, piVersion, piRequired, npmRequired);

      Object? recoveryError;
      try {
        await service.settingsTransaction(settings, (text) {
          final value = jsonDecode(text!) as Map<String, dynamic>;
          value['appProbe'] = 1;
          return jsonEncode(value);
        });
      } catch (e) {
        recoveryError = e;
      }
      final recoveryMap = tryDecode(settings.readAsStringSync());
      proof['recoverySaveFailed'] = recoveryError != null;
      proof['recoverySaveError'] = recoveryError?.toString();
      proof['recoveryText'] = settings.readAsStringSync();
      proof['recoveryHasSentinel'] = recoveryMap?['sentinel'] == 42;
      proof['recoveryHasRealField'] = recoveryMap?['realPiWriter'] == 1;
      proof['recoveryHasAppField'] = recoveryMap?['appProbe'] == 1;
      proof['recoveryLockReleased'] = !lockDir.existsSync();
    } finally {
      if (!holderExited) holder.kill();
      PathProviderPlatform.instance = originalPaths;
    }
    writeProof(name, proof);
    return proof;
  }

  Future<Map<String, Object?>> runFresh(Map<String, dynamic> c) async {
    final name = c['name'] as String;
    final support = Directory(c['support'] as String);
    final settings = File(c['settings'] as String);
    final lockDir = Directory('${settings.path}.lock');
    setManifest(c['manifest'] as String);
    PathProviderPlatform.instance = Paths(support.path);
    final proof = <String, Object?>{
      'case': name,
      'scope': 'actual EngineSetup.piCli + actual EngineService.settingsTransaction; '
          'fresh support with no runtime assets; fake path/native/manifest host boundary',
      'support': support.path,
      'settings': settings.path,
      'manifest': manifest,
      'before': settings.readAsStringSync(),
    };
    try {
      Object? piError;
      try {
        await EngineSetup.piCli();
      } catch (e) {
        piError = e;
      }
      proof['piErrorType'] = typeName(piError);
      final service = EngineService(platform: Native('$rootPath/native'));
      Object? saveError;
      try {
        await service.settingsTransaction(settings, (text) {
          final value = jsonDecode(text!) as Map<String, dynamic>;
          value['appProbe'] = 1;
          return jsonEncode(value);
        });
      } catch (e) {
        saveError = e;
      }
      final afterMap = tryDecode(settings.readAsStringSync());
      proof['saveError'] = saveError?.toString();
      proof['saveFailed'] = saveError != null;
      proof['after'] = settings.readAsStringSync();
      proof['keptSentinel'] = afterMap?['sentinel'] == 42;
      proof['wroteAppProbe'] = afterMap?['appProbe'] == 1;
      proof['lockCreated'] = lockDir.existsSync();
      proof['runtimePrepared'] = EngineSetup.hasRuntimeAssets(support);
    } finally {
      PathProviderPlatform.instance = originalPaths;
    }
    writeProof(name, proof);
    return proof;
  }

  for (final c in cases) {
    final name = c['name'] as String;
    final kind = c['kind'] as String;
    // RFC (DS1-after-lead16): the fresh path performs the real asset16 unpack
    // (21,951 files / 356 MB): measured 90 s warm and >120 s cold on this host, so a
    // flat 120 s gate sits inside the cache-noise band. Only the unpacking case gets a
    // measured budget; every held-lock case keeps the original 120 s.
    final budget = kind == 'fresh'
        ? const Timeout(Duration(seconds: 240))
        : const Timeout(Duration(seconds: 120));
    test('$kind case $name keeps the common settings lock contract', () async {
      final proof = kind == 'held' ? await runHeld(c) : await runFresh(c);
      if (kind == 'held') {
        expect(proof['holderFlagSeen'], true, reason: 'holder never signalled');
        expect(proof['lockPresentBefore'], true, reason: 'holder did not hold lock');
        expect(proof['holderAliveBeforeApp'], true);
        expect(proof['piErrorType'], 'EngineAssetsUnusableException',
            reason: 'existing-but-unusable assets must not be classified as never-installed');
        expect(proof['saveFailed'], true,
            reason: 'unlocked write must be refused visibly');
        expect(proof['unlockedWriteObserved'], false,
            reason: 'no write while a real external pi holds the lock');
        expect(proof['bytesUnchangedDuringLock'], true,
            reason: 'settings bytes must not change while another writer holds the lock');
        expect(proof['lockPresentDuring'], true,
            reason: 'app must not release a lock it does not own');
        expect(proof['holderAliveDuring'], true);
        expect(proof['startStatus'], isNot('running'),
            reason: 'unusable assets must not be reported as running');
        expect(proof['startError'], isNotNull);
        expect(proof['oldPiExit'], 0);
        expect(proof['afterPiCommitKeepsRealField'], true);
        expect(proof['afterPiCommitHasAppField'], false);
        expect(proof['appFieldLostAfterPiCommit'], false,
            reason: 'app field must not be written-then-lost');
        expect(proof['lockReleasedAfterHolder'], true);
        expect(proof['installedAfterRepair'], true,
            reason: 'repair fixture must restore the real install predicate');
        expect(proof['recoverySaveFailed'], false);
        expect(proof['recoveryHasSentinel'], true);
        expect(proof['recoveryHasRealField'], true);
        expect(proof['recoveryHasAppField'], true,
            reason: 'recovery save under the shared lock must keep both writers fields');
        expect(proof['recoveryLockReleased'], true);
      } else {
        expect(proof['piErrorType'], 'EngineAssetsNotInstalledException',
            reason: 'fresh support with no runtime assets is genuinely pre-install');
        final cannotPrepare = name == 'fresh-bad-manifest';
        expect(proof['saveFailed'], cannotPrepare,
            reason: 'first save prepares the real helper, otherwise fails closed');
        expect(proof['keptSentinel'], true);
        expect(proof['wroteAppProbe'], !cannotPrepare);
        expect(proof['runtimePrepared'], !cannotPrepare);
        expect(proof['lockCreated'], false,
            reason: 'completed or refused transaction leaves no owned lock behind');
      }
    }, timeout: budget);
  }
}
