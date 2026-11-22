import 'dart:convert';
import 'dart:io';
import 'app/lib/engine_log.dart';

void main(List<String> args) {
  final kind=args[0], count=int.parse(args[1]);
  final input=(kind=='escaped' ? r'{\"api_key\":\"' : r'{"api_key":"')+List.filled(count,r'\').join();
  final timer=Stopwatch()..start();
  final output=EngineLog.redactText(input);
  print(jsonEncode({'kind':kind,'backslashes':count,'elapsedUs':timer.elapsedMicroseconds,'same':output==input,'characters':input.length}));
}
