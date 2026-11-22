import 'dart:convert';
import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:pipocket/chat_reducer.dart';
import 'package:pipocket/markdown_view.dart';
import 'package:pipocket/theme.dart';
import 'package:pipocket/ui/chat.dart';

Widget renderBlock(BuildContext context, ChatBlock b) {
  final tokens = PiTokens.of(context);
  final metrics = PiMetrics.of(context);
  final dense = metrics.compact || MediaQuery.sizeOf(context).width < 700;
  switch (b.kind) {
    case 'tool':
      return PiToolCallCard(
        toolName: b.toolName.isEmpty ? 'tool' : b.toolName,
        args: b.args.isEmpty ? '...' : b.args.replaceAll('\n', ' '),
        output: b.output,
        images: b.images,
        seconds: b.seconds,
        running: b.runningTool,
        aborted: b.aborted,
        isError: b.isError,
        dense: dense,
      );
    case 'image':
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 6),
        child: PiImageStrip(images: b.images, dense: metrics.compact),
      );
    case 'error':
      return PiErrorCard(text: b.text, dense: metrics.compact);
    case 'thinking':
      return PiThinkingTile(text: b.text.trim(), seconds: b.seconds, dense: metrics.compact);
    default:
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 8),
        child: Row(crossAxisAlignment: CrossAxisAlignment.end, children: <Widget>[
          Flexible(
            child: MarkdownView(
              source: b.visible,
              base: piText(tokens, size: metrics.bodySize, height: metrics.bodyHeight, color: tokens.text),
            ),
          ),
        ]),
      );
  }
}

Widget renderMessage(BuildContext context, ChatMessage m) {
  if (m.role == 'user') {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: Text(m.blocks.isEmpty ? '' : m.blocks.first.text),
    );
  }
  return Column(
    crossAxisAlignment: CrossAxisAlignment.start,
    children: <Widget>[for (final block in m.blocks) renderBlock(context, block)],
  );
}

int semanticsCount(SemanticsNode node, List<String> labels) {
  var count = 1;
  final data = node.getSemanticsData();
  if (data.label.isNotEmpty) labels.add(data.label);
  node.visitChildren((child) {
    count += semanticsCount(child, labels);
    return true;
  });
  return count;
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  testWidgets('real large frames render layout and semantics', (tester) async {
    final config = jsonDecode(File(Platform.environment['C3_LAYOUT_CONFIG'] as String).readAsStringSync()) as Map<String, dynamic>;
    final wireLines = File(config['wire'] as String).readAsLinesSync();
    final reducer = ChatReducer();
    var frames = 0, responses = 0;
    for (final line in wireLines) {
      final text = line.trim();
      if (text.isEmpty) continue;
      final decoded = jsonDecode(text);
      if (decoded is! Map) continue;
      final frame = decoded.cast<String, dynamic>();
      if (frame['type'].toString() == 'response') { responses++; continue; }
      reducer.handleEvent(frame);
      frames++;
    }
    List<ChatBlock> toolCards() => reducer.msgs
        .expand((message) => message.blocks)
        .where((block) => block.kind == 'tool')
        .toList();
    final cards = toolCards();
    final report = <String, dynamic>{
      'scope': 'replay of the FINAL16 host large wire (redacted) through the real ChatReducer, then the product PiToolCallCard/PiImageStrip widgets composed as ChatPage._render does; widget-level layout/semantics only, not a device page claim',
      'wireFile': config['wire'],
      'wireLines': wireLines.length,
      'framesReplayed': frames,
      'responseLinesSkipped': responses,
      'cards': cards.map((card) => <String, dynamic>{
            'id': card.id,
            'args': card.args.length,
            'output': card.output,
            'images': card.images.length,
            'running': card.runningTool,
            'error': card.isError,
            'aborted': card.aborted,
          }).toList(),
      'surfaces': <Map<String, dynamic>>[],
    };
    final surfaces = <List<double>>[
      <double>[800, 1280],
      <double>[1600, 1000],
    ];
    for (final surface in surfaces) {
      final width = surface[0];
      final height = surface[1];
      await tester.binding.setSurfaceSize(Size(width, height));
      final layoutWatch = Stopwatch()..start();
      await tester.pumpWidget(MaterialApp(
        theme: buildThemeData(PiTokens.fallback),
        home: Scaffold(
          body: SafeArea(
            child: Builder(builder: (context) {
              return ListView(
                padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                children: <Widget>[for (final message in reducer.msgs) renderMessage(context, message)],
              );
            }),
          ),
        ),
      ));
      await tester.pump();
      layoutWatch.stop();
      final exception = tester.takeException();
      final handle = tester.ensureSemantics();
      await tester.pump();
      final labels = <String>[];
      var nodes = 0;
      final root = tester.binding.pipelineOwner.semanticsOwner?.rootSemanticsNode;
      if (root != null) nodes = semanticsCount(root, labels);
      handle.dispose();
      final cardFinder = find.byType(PiToolCallCard);
      final rects = <Rect>[];
      for (var i = 0; i < cardFinder.evaluate().length; i++) {
        rects.add(tester.getRect(cardFinder.at(i)));
      }
      var overlap = false;
      for (var i = 0; i < rects.length; i++) {
        for (var j = i + 1; j < rects.length; j++) {
          if (rects[i].overlaps(rects[j])) overlap = true;
        }
      }
      final imageStrips = find.byType(PiImageStrip).evaluate().length;
      final scrollables = find.byType(Scrollable).evaluate().length;
      report['surfaces'].add(<String, dynamic>{
        'width': width,
        'height': height,
        'layoutMs': layoutWatch.elapsedMicroseconds / 1000.0,
        'pumpException': exception == null ? null : exception.toString(),
        'toolCardWidgets': cardFinder.evaluate().length,
        'toolCardRects': rects.map((rect) => <String, dynamic>{'left': rect.left, 'top': rect.top, 'width': rect.width, 'height': rect.height}).toList(),
        'cardOverlap': overlap,
        'imageStrips': imageStrips,
        'semanticsNodes': nodes,
        'semanticsLabelsSample': labels.take(12).toList(),
        'scrollables': scrollables,
      });
    }
    await tester.binding.setSurfaceSize(null);
    File(config['result'] as String).writeAsStringSync(jsonEncode(report));
    expect(report['framesReplayed'] as int, greaterThan(500));
    expect(cards.length, 3);
    expect(cards.any((card) => card.args.length >= 512000), isTrue);
    expect(cards.every((card) => card.images.length == 1), isTrue);
    for (final row in report['surfaces'] as List) {
      final surface = row as Map<String, dynamic>;
      expect(surface['pumpException'], isNull);
      expect(surface['toolCardWidgets'], 3);
      expect(surface['cardOverlap'], isFalse);
      expect(surface['imageStrips'], 3);
      expect(surface['semanticsNodes'] as int, greaterThan(10));
      expect(surface['layoutMs'] as num, greaterThan(0));
    }
  });
}

