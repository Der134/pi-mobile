import 'dart:async';
import 'dart:convert';
import 'dart:io';

// The engine already ships this dependency; resolve from its actual CLI path.
const settingsLockProgram = r"""
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const lockfile = require('node:module').createRequire(process.argv[1])('proper-lockfile');
(async () => {
  const file = process.argv[2];
  const input = readline.createInterface({ input: process.stdin });
  const messages = input[Symbol.asyncIterator]();
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const release = await lockfile.lock(file, {
    realpath: false, retries: { retries: 250, minTimeout: 20, maxTimeout: 20, randomize: false }
  });
  let temp;
  try {
    const text = fs.existsSync(file) ? new TextDecoder('utf-8', { fatal: true }).decode(fs.readFileSync(file)) : null;
    process.stdout.write(JSON.stringify({ text }) + '\n');
    const message = await messages.next();
    if (message.done) return;
    const { next } = JSON.parse(message.value);
    if (typeof next !== 'string') throw new Error('Invalid settings transaction');
    const decoded = JSON.parse(next);
    if (!decoded || typeof decoded !== 'object' || Array.isArray(decoded)) throw new Error('Settings must be an object');
    temp = `${file}.tmp-${process.pid}-${Date.now()}`;
    const mode = fs.existsSync(file) ? fs.statSync(file).mode : 0o600;
    fs.writeFileSync(temp, next, { flag: 'wx', mode });
    fs.renameSync(temp, file);
    process.stdout.write('{"committed":true}\n');
  } finally {
    if (temp && fs.existsSync(temp)) fs.unlinkSync(temp);
    await release();
    input.close();
  }
})().catch(error => { console.error(error.stack || String(error)); process.exitCode = 1; });
""";

Future<void> commitSettingsProcess(Process locker, String Function(String?) change) async {
  final errors = locker.stderr.transform(utf8.decoder).join();
  final output = StreamIterator(locker.stdout.transform(utf8.decoder).transform(const LineSplitter()));
  Object? failure;
  try {
    if (!await output.moveNext()) throw StateError('Settings transaction exited before reading');
    final frame = jsonDecode(output.current) as Map<String, dynamic>;
    final next = change(frame['text'] as String?);
    locker.stdin.writeln(jsonEncode({'next': next}));
    await locker.stdin.close();
    if (!await output.moveNext() || jsonDecode(output.current)['committed'] != true) {
      throw StateError('Settings transaction exited before commit acknowledgement');
    }
  } catch (error) {
    failure = error;
    rethrow;
  } finally {
    try { await locker.stdin.close(); } on StateError { /* already closed */ }
    final exit = await locker.exitCode;
    final errorText = await errors;
    await output.cancel();
    if (failure == null && exit != 0) throw StateError('Settings lock helper failed ($exit): $errorText');
  }
}
