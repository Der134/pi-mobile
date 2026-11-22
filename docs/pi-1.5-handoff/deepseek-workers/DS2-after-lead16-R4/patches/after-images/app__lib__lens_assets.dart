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
    // 受管工具入口只有一个来源：nativeLibraryDir 的 ELF 必须用绝对路径执行。
    // 目标必须是绝对路径，且链接只允许出现在下面声明的两个受管相对路径。
    final managedTarget = native.absolute.path;
    if (!Uri.file(managedTarget).isAbsolute) {
      throw const FormatException('lens 原生工具路径必须是绝对路径');
    }
    final managedLinks = <String, String>{
      'tools/node_modules/.bin/ast-grep': managedTarget,
      'tools/node_modules/.bin/sg': managedTarget,
    };
    if (!_installer.isInstalled(support, name, version, const []) ||
        !_matches(dest, files, managedLinks: managedLinks)) {
      await _installer.install(support, name, archive, version, files.keys.toList(),
        validateStage: (stage) {
          if (!_matches(stage, files)) throw const FormatException('lens 暂存资产校验失败');
        });
    }
    if (!_matches(dest, files, managedLinks: managedLinks)) {
      throw const FormatException('lens 安装资产校验失败');
    }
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
        if (link.targetSync() == managedTarget) continue;
        link.deleteSync();
      } else if (type != FileSystemEntityType.notFound) {
        throw FileSystemException('lens 工具入口已被普通文件占用', path);
      }
      Link(path).createSync(managedTarget);
    }
    // Android：ast-grep 0.51.0 用裸 argv[0] 时无法取得自己的 realpath（DS2-R2 实测
    // "Unable to get realpath of ast-grep"；同一 ELF 用带路径分隔符的绝对形式正常）。
    // pi-lens 既有的受管工具解析器只认 <TOOLS_DIR>/node_modules/.bin/<binary>，而
    // LensRuntime.environment 已把 TOOLS_DIR 导出为 PIPOCKET_LENS_TOOLS_DIR。
    // 所以把 nativeLibraryDir 的 ELF 以绝对链接放进该唯一受管目录，供 lens 绝对路径
    // 发现；不删除未知普通文件/目录，非受管目标链接不做清理而是硬失败交恢复/重置。
    final toolsDir = Directory('${dest.path}/tools');
    final toolsType = FileSystemEntity.typeSync(toolsDir.path, followLinks: false);
    if (toolsType == FileSystemEntityType.notFound) {
      toolsDir.createSync(recursive: true);
    } else if (toolsType != FileSystemEntityType.directory) {
      throw const FileSystemException('lens 受管工具目录不可用');
    }
    final managedBin = Directory('${toolsDir.path}/node_modules/.bin');
    final binType = FileSystemEntity.typeSync(managedBin.path, followLinks: false);
    if (binType == FileSystemEntityType.notFound) {
      managedBin.createSync(recursive: true);
    } else if (binType != FileSystemEntityType.directory) {
      throw const FileSystemException('lens 受管工具 bin 目录不可用');
    }
    for (final entry in managedLinks.entries) {
      final toolPath = '${dest.path}/${entry.key}';
      final toolType = FileSystemEntity.typeSync(toolPath, followLinks: false);
      if (toolType == FileSystemEntityType.link) {
        final link = Link(toolPath);
        if (link.targetSync() == entry.value) continue;
        final target = link.targetSync();
        final stale = Uri.file(target).isAbsolute && !File(target).existsSync();
        if (stale) {
          link.deleteSync();
        } else {
          throw FileSystemException('lens 受管工具链接指向非受管目标', toolPath);
        }
      } else if (toolType != FileSystemEntityType.notFound) {
        throw FileSystemException('lens 受管工具入口已被普通文件/目录占用', toolPath);
      }
      Link(toolPath).createSync(entry.value);
    }
    return LensRuntime(dest.path, bin.path);
  }

  bool _matches(Directory root, Map<String, String> files,
      {Map<String, String> managedLinks = const {}}) {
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
      final relative = entry.path.substring(root.path.length + 1).replaceAll('\\', '/');
      if (entry is Link) {
        final target = managedLinks[relative];
        if (target == null || files.containsKey(relative)) return false;
        if (entry.targetSync() != target) return false;
        continue;
      }
      if (entry is File) {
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
