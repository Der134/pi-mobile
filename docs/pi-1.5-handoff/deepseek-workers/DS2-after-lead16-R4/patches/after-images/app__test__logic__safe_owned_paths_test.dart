import 'dart:io';

import '../../lib/workspace_paths.dart';

/// DS2-R4: App-owned path canonicalization used by /cd session seeding.
/// Android exposes the app data dir through namespace aliases (/data/user/0); the
/// strict user-path check rejects those, so App-owned session paths resolve first.
void check(bool value, String message) {
  if (!value) throw StateError('CHECK FAILED: $message');
  stdout.writeln('PASS $message');
}

Future<void> main() async {
  final root = Directory.systemTemp.createTempSync('ds2r4-owned-paths-');
  try {
    final sep = Platform.pathSeparator;
    final missingTail = canonicalizeOwnedPath('${root.path}${sep}pihome${sep}sessions');
    check(missingTail.endsWith('${sep}pihome${sep}sessions'),
        'missing tail is appended after the resolved existing prefix');
    check(File(missingTail).parent.parent.existsSync(),
        'resolved existing prefix exists on disk');

    final sessions = Directory('${root.path}${sep}pihome${sep}sessions')
      ..createSync(recursive: true);
    final resolved = canonicalizeOwnedPath(sessions.path);
    check(Directory(resolved).existsSync(), 'existing owned dir resolves to a real dir');
    check(resolved == Directory(sessions.path).resolveSymbolicLinksSync(),
        'existing owned dir equals the platform-resolved path');

    check(canonicalizeOwnedPath(resolved) == resolved, 'canonicalization is idempotent');
    check(sessionSlug('/data/user/0/pkg/files') == '--data-user-0-pkg-files--',
        'session slug semantics unchanged');
    stdout.writeln('safe_owned_paths: 全部通过');
  } finally {
    if (root.existsSync()) root.deleteSync(recursive: true);
    check(!root.existsSync(), 'temporary root cleaned up');
  }
}
