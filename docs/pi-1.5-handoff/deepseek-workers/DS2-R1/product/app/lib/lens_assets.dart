import 'dart:convert';
import 'dart:io';

import 'package:crypto/crypto.dart';

import 'engine_asset_transaction.dart';

class LensRuntime {
  const LensRuntime(this.root, this.bin);
  final String root, bin;
  Map<String, String> get environment => {
    'PIPOCKET_LENS_PACKAGE_ROOT': '$root/npm/node_modules/pi-lens',
    'PIPOCKET_LENS_TOOLS_DIR': '$root/tools',
    'PI_LENS_DISABLE_TOOL_INSTALL': '1',
    'TSSERVER_PATH': '$root/tools/node_modules/typescript/lib/tsserver.js',
  };
}

class LensAssets {
  LensAssets(this._installer);
  final EngineAssetTransaction _installer;
  static const name = 'pipocket-lens-assets';
  static const binName = 'pipocket-lens-bin';

  /// 同一 support 根上的 lens 资产操作（安装/校验/重置）串行执行：
  /// 重置不得与正在进行的安装交错，[_removeStale] 也不得回收仍在使用的 stage。
  static final Map<String, Future<void>> _gates = {};

  static Future<T> _serialized<T>(
      String supportPath, Future<T> Function() action) {
    final previous = _gates[supportPath];
    final result = previous == null
        ? Future<T>.sync(action)
        : previous.then<T>((_) => action());
    final tail = result.then<void>((_) {}, onError: (Object error, StackTrace stack) {});
    _gates[supportPath] = tail;
    tail.whenComplete(() {
      if (identical(_gates[supportPath], tail)) _gates.remove(supportPath);
    });
    return result;
  }

  Future<LensRuntime> ensure(Directory support, List<int> archive,
          String manifestText, String nativeDir) =>
      _serialized(support.path,
          () => _ensureOnce(support, archive, manifestText, nativeDir));

  /// 公开恢复路线（P1）：把 lens 托管树/工具目录及崩溃残留移入隔离目录。
  /// 不触碰 pihome、会话、settings 或用户 lens 状态；下一次 [ensure] 会从内置归档重装。
  Future<Directory> reset(Directory support) =>
      _serialized(support.path, () => _installer.forceResetEntries(support,
          names: const [name, binName],
          prefixes: ['.$name-old-', '.$name-staging-']));

  Future<LensRuntime> _ensureOnce(Directory support, List<int> archive,
      String manifestText, String nativeDir) async {
    final manifest = jsonDecode(manifestText) as Map<String, dynamic>;
    final version = manifest['version'] as int;
    if (version <= 0 || manifest['piLensVersion'] != '4.4.8' ||
        sha256.convert(archive).toString() != manifest['archiveSha256']) {
      throw const FormatException('lens 资产清单或归档校验失败');
    }
    final native = File('$nativeDir/libast_grep.so');
    final header = native.openSync();
    final bytes = header.readSync(20);
    header.closeSync();
    if (bytes.length != 20 || bytes[0] != 0x7f || bytes[1] != 0x45 ||
        bytes[2] != 0x4c || bytes[3] != 0x46 || bytes[4] != 2 ||
        bytes[5] != 1 || bytes[18] != 183 || bytes[19] != 0 ||
        (await sha256.bind(native.openRead()).first).toString() != manifest['nativeSha256']) {
      throw const FormatException('lens 原生工具 ABI 或内容校验失败');
    }
    final files = (manifest['files'] as Map<String, dynamic>).cast<String, String>();
    final dest = Directory('${support.path}/$name');
    if (FileSystemEntity.typeSync(dest.path, followLinks: false) == FileSystemEntityType.link) {
      throw const FileSystemException('lens 资产目录是符号链接');
    }
    if (!_installer.isInstalled(support, name, version, const []) || !_matches(dest, files)) {
      await _installer.install(support, name, archive, version, files.keys.toList(),
        validateStage: (stage) {
          if (!_matches(stage, files)) throw const FormatException('lens 暂存资产校验失败');
        });
    }
    if (!_matches(dest, files)) throw const FormatException('lens 安装资产校验失败');
    await _removeStale(support);
    final bin = Directory('${support.path}/$binName');
    if (FileSystemEntity.typeSync(bin.path, followLinks: false) == FileSystemEntityType.link) {
      throw const FileSystemException('lens 工具目录是符号链接');
    }
    bin.createSync(recursive: true);
    for (final command in const ['ast-grep', 'sg']) {
      final path = '${bin.path}/$command';
      final type = FileSystemEntity.typeSync(path, followLinks: false);
      if (type == FileSystemEntityType.link) {
        final link = Link(path);
        if (link.targetSync() == native.path) continue;
        link.deleteSync();
      } else if (type != FileSystemEntityType.notFound) {
        throw FileSystemException('lens 工具入口已被普通文件占用', path);
      }
      Link(path).createSync(native.path);
    }
    return LensRuntime(dest.path, bin.path);
  }

  bool _matches(Directory root, Map<String, String> files) {
    if (FileSystemEntity.typeSync(root.path, followLinks: false) != FileSystemEntityType.directory) return false;
    for (final entry in files.entries) {
      final parts = entry.key.split('/');
      if (parts.any((part) => part.isEmpty || part == '.' || part == '..' || part.contains('\\'))) {
        throw const FormatException('lens 资产清单路径无效');
      }
      var path = root.path;
      for (var i = 0; i < parts.length; i++) {
        path = '$path/${parts[i]}';
        final expected = i == parts.length - 1 ? FileSystemEntityType.file : FileSystemEntityType.directory;
        if (FileSystemEntity.typeSync(path, followLinks: false) != expected) return false;
      }
      if (sha256.convert(File(path).readAsBytesSync()).toString() != entry.value) return false;
    }
    for (final entry in root.listSync(recursive: true, followLinks: false)) {
      if (entry is Link) return false;
      if (entry is File) {
        final relative = entry.path.substring(root.path.length + 1).replaceAll('\\', '/');
        if (relative != '.installed' && !files.containsKey(relative)) return false;
      }
    }
    return true;
  }

  /// 安装/启动被中断后可能留下本名下的旧目录（已提交的备份或半截暂存）。
  /// 只有托管树整体校验通过后才回收：此时不存在进行中的安装事务，残留只可能
  /// 来自上次被中断的安装；校验失败时保留现场交给恢复/重置流程，不猜测删除。
  Future<void> _removeStale(Directory support) async {
    for (final entry in support.listSync(followLinks: false)) {
      final base = entry.path.split(Platform.pathSeparator).last;
      if (!base.startsWith('.$name-old-') &&
          !base.startsWith('.$name-staging-')) {
        continue;
      }
      if (FileSystemEntity.typeSync(entry.path, followLinks: false) !=
          FileSystemEntityType.directory) {
        continue;
      }
      try {
        await Directory(entry.path).delete(recursive: true);
      } catch (_) {
        // 回收失败不阻断本次启动；下次校验通过时再试。
      }
    }
  }
}
