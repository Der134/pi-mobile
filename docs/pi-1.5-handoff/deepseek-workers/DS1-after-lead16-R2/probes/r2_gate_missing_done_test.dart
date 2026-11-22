
// R2 gate probe: a case that kills its own process before any testDone/done event,
// so the entry must report a missing terminal state (exit 6) instead of "pass".
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

void main() {
  test('gate probe missing terminal state', () async {
    await Future<void>.delayed(const Duration(milliseconds: 200));
    exit(7);
  });
}
