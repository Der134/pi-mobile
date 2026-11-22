
// R2 gate probe: a case that outlives the entry's hard timeout on purpose, writing to
// its own directory while it runs, so the entry must kill only its own tree (exit 124)
// and the caller can prove the writes stop and an unrelated sentinel survives.
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

void main() {
  test('gate probe outlives hard timeout', () async {
    final root = Platform.environment['DS1_ISO_ROOT']!;
    final dir = Directory(root + '/hard-timeout')..createSync(recursive: true);
    final file = File(dir.path + '/progress.log');
    for (var i = 1; i <= 120; i++) {
      file.writeAsStringSync('tick ' + i.toString() + '\n', mode: FileMode.append, flush: true);
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
  }, timeout: Timeout(const Duration(seconds: 300)));
}
