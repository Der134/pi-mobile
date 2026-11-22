from pathlib import Path
import json

out=Path(__file__).resolve().parent
variant=Path(json.loads((out/'variant-inputs.json').read_text(encoding='utf8'))['variant'])
file=variant/'app/lib/engine_log.dart'
original=file.read_bytes()
text=original.decode('utf8').replace('\r\n','\n')
before='''    s = s.replaceAll(RegExp(r'\\bAIza[A-Za-z0-9_-]{20,}'), '***');'''
block=r'''    return _redactText(s, _jsonSecretRe, _bearerRe);
  }

  static final _fragmentBearerRe =
      RegExp(r"""(Bearer\s+)[^\s"'\\,;{}\[\]<>]+""", caseSensitive: false);
  static final _fragmentJsonSecretRe = RegExp(
      r'("(?:key|apiKey|api_key|token|password|client_secret|access_token|authorization)"\s*:\s*")((?:\\.|[^"\\])*)(")',
      caseSensitive: false);
  static final _escapedJsonSecretRe = RegExp(
      r'(\\"(?:key|apiKey|api_key|token|password|client_secret|access_token|authorization)\\"\s*:\s*\\")((?:\\\\.|[^\\]|\\(?!"))*)(\\")',
      caseSensitive: false);

  /// Redacts text and JSON fragments without unescaping or re-encoding them.
  static String redactText(String s) {
    s = s.replaceAllMapped(_escapedJsonSecretRe, (m) => '${m[1]}***${m[3]}');
    return _redactText(s, _fragmentJsonSecretRe, _fragmentBearerRe);
  }

  static String _redactText(String s, RegExp jsonSecretRe, RegExp bearerRe) {
    s = s.replaceAll(RegExp(r'\bAIza[A-Za-z0-9_-]{20,}'), '***');'''
assert before in text
text=text.replace(before,block)
text=text.replace('replaceAllMapped(_jsonSecretRe,', 'replaceAllMapped(jsonSecretRe,')
text=text.replace('replaceAllMapped(_bearerRe,', 'replaceAllMapped(bearerRe,')
file.write_bytes(text.replace('\n','\r\n').encode('utf8') if b'\r\n' in original else text.encode('utf8'))
file=variant/'app/lib/engine_service.dart'
text=file.read_text(encoding='utf8')
assert text.count('EngineLog.redactLine(value)')==1 and text.count('return EngineLog.redactLine(raw);')==1
text=text.replace('EngineLog.redactLine(value)', 'EngineLog.redactText(value)').replace('return EngineLog.redactLine(raw);', 'return EngineLog.redactText(raw);')
file.write_text(text,encoding='utf8',newline='\n')
print('diagnostic-only variant changed two source files')
