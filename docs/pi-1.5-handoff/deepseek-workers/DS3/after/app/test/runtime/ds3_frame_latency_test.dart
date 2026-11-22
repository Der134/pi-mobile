/// DS3 render-layer boundary measurement.
///
/// Scope: a tool-terminal reducer state change -> the next completed Flutter frame.
/// The event input is synthetic (fake data, no device); this file measures the frame
/// machinery only and must not be quoted as a device/GPU latency.
library;

import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

void main() {
  testWidgets('reducer state change reaches the next completed frame', (tester) async {
    final notifier = ValueNotifier<int>(0);
    final latenciesUs = <int>[];
    int pendingSinceUs = 0;
    await tester.pumpWidget(Directionality(
      textDirection: TextDirection.ltr,
      child: ValueListenableBuilder<int>(
        valueListenable: notifier,
        builder: (context, value, _) {
          WidgetsBinding.instance.addPostFrameCallback((_) {
            if (pendingSinceUs != 0) {
              latenciesUs.add(DateTime.now().microsecondsSinceEpoch - pendingSinceUs);
              pendingSinceUs = 0;
            }
          });
          return Text('cards=$value');
        },
      ),
    ));
    for (var i = 1; i <= 20; i++) {
      pendingSinceUs = DateTime.now().microsecondsSinceEpoch; // same tick as an engine event handler
      notifier.value = i;
      await tester.pump();
      await tester.pump(); // flush the post-frame callback
    }
    expect(latenciesUs.length, 20);
    // In the synchronous test clock a frame can complete within the same microsecond,
    // so zero-duration samples are expected; what must hold is that every injected
    // state change was followed by a completed frame.
    final positive = latenciesUs.where((us) => us > 0).length;
    expect(positive, greaterThan(0));
    final sorted = [...latenciesUs]..sort();
    final report = {
      'scope': 'synthetic render layer: reducer state change -> next completed frame; no device, no engine',
      'samples': latenciesUs.length,
      'minUs': sorted.first,
      'medianUs': sorted[sorted.length ~/ 2],
      'maxUs': sorted.last,
      'zeroDurationSamples': latenciesUs.where((us) => us == 0).length,
      'latenciesUs': latenciesUs,
    };
    final out = Platform.environment['DS3_FRAME_RESULT'];
    if (out != null && out.isNotEmpty) {
      File(out).writeAsStringSync(jsonEncode(report));
    }
    print('DS3_FRAME_RESULT ${jsonEncode(report)}');
  });
}
