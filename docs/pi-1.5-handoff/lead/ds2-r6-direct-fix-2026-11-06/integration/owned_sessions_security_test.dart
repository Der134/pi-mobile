import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
// ignore: depend_on_referenced_packages
import 'package:path_provider_platform_interface/path_provider_platform_interface.dart';
import 'package:pipocket/engine_service.dart';
import 'package:pipocket/session_manager.dart';
import 'package:pipocket/workspace_manager.dart';
import 'engine_lifecycle_test.dart' show Fixture;
import 'settings_override.dart';

class _Paths extends PathProviderPlatform {
  _Paths(this.path);
  final String path;
  @override
  Future<String?> getApplicationSupportPath() async => path;
}

void _junction(String link, String target) {
  if (Platform.isWindows) {
    final r = Process.runSync('cmd', ['/c', 'mklink', '/J', link, target]);
    if (r.exitCode != 0) throw StateError('${r.stdout}\n${r.stderr}');
  } else {
    Link(link).createSync(target);
  }
}

void _removeJunction(String link) {
  if (Platform.isWindows) {
    final r = Process.runSync('cmd', ['/c', 'rmdir', link]);
    if (r.exitCode != 0) throw StateError('${r.stdout}\n${r.stderr}');
  } else {
    Link(link).deleteSync();
  }
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  test('session import refuses redirected sessions root before copying', () async {
    final fixture = Fixture();
    final original = PathProviderPlatform.instance;
    final home = Directory('${fixture.root.path}${Platform.pathSeparator}pihome')..createSync();
    final outside = Directory('${fixture.root.path}${Platform.pathSeparator}outside')..createSync();
    final sessions = '${home.path}${Platform.pathSeparator}sessions';
    final crafted = WorkspaceManager.craftSession(cwd: fixture.root.path);
    final input = File('${fixture.root.path}${Platform.pathSeparator}${crafted.name}')
      ..writeAsStringSync(crafted.body);
    try {
      PathProviderPlatform.instance = _Paths(fixture.root.path);
      EngineService.debugSettingsTransactionOverride = passthroughSettingsTransaction;
      await fixture.service.start();
      _junction(sessions, outside.path);
      final manager = SessionManager(service: fixture.service);
      await expectLater(manager.importSessionFile(input.path).timeout(const Duration(seconds: 3)), throwsArgumentError);
      expect(outside.listSync(), isEmpty);
    } finally {
      if (FileSystemEntity.typeSync(sessions, followLinks: false) == FileSystemEntityType.link) {
        _removeJunction(sessions);
      }
      EngineService.debugSettingsTransactionOverride = null;
      await fixture.dispose();
      PathProviderPlatform.instance = original;
    }
  });
  test('sessions junction refused independently', () async {
    final root = Directory.systemTemp.createTempSync('owned-sessions-only-');
    final support = Directory('${root.path}${Platform.pathSeparator}support')..createSync();
    final home = Directory('${support.path}${Platform.pathSeparator}pihome')..createSync();
    final outside = Directory('${root.path}${Platform.pathSeparator}outside')..createSync();
    final sessions = '${home.path}${Platform.pathSeparator}sessions';
    final original = PathProviderPlatform.instance;
    try {
      _junction(sessions, outside.path);
      PathProviderPlatform.instance = _Paths(support.path);
      await expectLater(WorkspaceManager.instance.sessionsRoot(), throwsArgumentError);
    } finally {
      PathProviderPlatform.instance = original;
      _removeJunction(sessions);
      root.deleteSync(recursive: true);
    }
  });
  test('support alias accepted, pihome and sessions links refused', () async {
    final root = Directory.systemTemp.createTempSync('owned-sessions-');
    final support = Directory('${root.path}${Platform.pathSeparator}support')..createSync();
    final outside = Directory('${root.path}${Platform.pathSeparator}outside')..createSync();
    final alias = '${root.path}${Platform.pathSeparator}alias';
    final home = '${support.path}${Platform.pathSeparator}pihome';
    final sessions = '$home${Platform.pathSeparator}sessions';
    final original = PathProviderPlatform.instance;
    final links = <String>[];
    try {
      _junction(alias, support.path);
      links.add(alias);
      PathProviderPlatform.instance = _Paths(alias);
      final missing = await WorkspaceManager.instance.sessionsRoot();
      expect(missing.path, '${support.resolveSymbolicLinksSync()}${Platform.pathSeparator}pihome${Platform.pathSeparator}sessions');
      _junction(home, outside.path);
      links.add(home);
      await expectLater(WorkspaceManager.instance.sessionsRoot(), throwsArgumentError);
      _removeJunction(links.removeLast());
      Directory(home).createSync();
      _junction(sessions, outside.path);
      links.add(sessions);
      await expectLater(WorkspaceManager.instance.sessionsRoot(), throwsArgumentError);
      _removeJunction(links.removeLast());
      Directory(sessions).createSync();
      final normal = await WorkspaceManager.instance.sessionsRoot();
      expect(normal.resolveSymbolicLinksSync(), Directory(sessions).resolveSymbolicLinksSync());
    } finally {
      PathProviderPlatform.instance = original;
      for (final link in links.reversed) { _removeJunction(link); }
      root.deleteSync(recursive: true);
    }
  });
}
