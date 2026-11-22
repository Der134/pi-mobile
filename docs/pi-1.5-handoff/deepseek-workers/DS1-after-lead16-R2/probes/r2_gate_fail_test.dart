
// R2 gate probe: a case that fails on purpose (assertion failure).
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('gate probe failing case', () async {
    expect(1, 2, reason: 'deliberate failure to exercise the entry exit gate');
  });
}
