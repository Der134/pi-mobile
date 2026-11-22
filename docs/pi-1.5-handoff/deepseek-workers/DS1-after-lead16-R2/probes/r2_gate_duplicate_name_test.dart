
// R2 gate probe: two cases with the identical name, so an exact-name selector matches
// two tests and the entry must refuse the ambiguous run (exit 4).
import 'package:flutter_test/flutter_test.dart';

void main() {
  test('gate probe duplicate name', () async {
    expect(1, 1);
  });
  test('gate probe duplicate name', () async {
    expect(2, 2);
  });
}
