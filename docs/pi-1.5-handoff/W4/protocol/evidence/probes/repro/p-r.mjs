// W4 P-R：RPC JSONL 帧健壮性（引擎侧实测；App 侧 Framing 源码见报告）。
// 断言：任意字节切分/交错请求下每个 id 恰好一个 response；未知字段不崩；
// 未知扩展回执被忽略且不影响后续命令；EOF 无换行时最后一帧的实际行为。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, chunkWrite, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-r');
mkdirp(root);
const result = { probe: 'P-R', engine: '1.5.0 W3 candidate', cli: path.join(BASE, 'engine', 'pi-apk', 'dist', 'cli.js'), cases: [], errors: [] };

// ── Case 1：同一流按 1/7/4096 字节切分 + 两 id 交错；一次 4096 块含多行 ──────
{
  const e = startEngine({ tag: 'pr1', agent: path.join(root, 'agent'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e.sleep(1200);
  const a = JSON.stringify({ type: 'get_state', id: 'chunk-a' }) + '\n';
  const b = JSON.stringify({ type: 'get_commands', id: 'chunk-b' }) + '\n';
  // 先写 get_state 的极小片段（1/7 字节），再整帧写 get_commands（触发块内多行），交错再发一次。
  chunkWrite(e, a, [1, 7, 4096]);
  chunkWrite(e, b, [4096]);
  chunkWrite(e, a.replace('chunk-a', 'chunk-a2'), [7, 1]);
  chunkWrite(e, b.replace('chunk-b', 'chunk-b2'), [1]);
  await e.sleep(2500);
  const ids = ['chunk-a', 'chunk-b', 'chunk-a2', 'chunk-b2'];
  for (const id of ids) {
    const hits = e.transcript.filter((x) => x.dir === 'out' && x.obj.type === 'response' && x.obj.id === id);
    result.cases.push({ case: 'chunked-interleaved', id, responses: hits.length,
      success: hits.length === 1 ? hits[0].obj.success : null,
      command: hits.length === 1 ? hits[0].obj.command : null });
  }
  await finish(e, path.join(root, 'case1.json'));
}

// ── Case 2：未知字段（含 U+2028/U+2029 在 JSON 字符串内）+ 未知扩展回执 ──────
{
  const e = startEngine({ tag: 'pr2', agent: path.join(root, 'agent2'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e.sleep(1200);
  const unknown = await e.request({ type: 'get_state', id: 'unknown-fields', zzz: { a: [1, 2, 3] }, sep: 'x\u2028y\u2029z' });
  result.cases.push({ case: 'unknown-fields', id: 'unknown-fields', success: unknown.success === true, command: unknown.command });
  e.send({ type: 'extension_ui_response', id: 'no-such-request', value: 'x' });
  await e.sleep(300);
  const after = await e.request({ type: 'get_state', id: 'after-stray-response' });
  result.cases.push({ case: 'stray-extension-response', id: 'after-stray-response',
    success: after.success === true, note: 'engine ignores extension_ui_response without pending id and keeps serving' });
  await finish(e, path.join(root, 'case2.json'));
}

// ── Case 3：EOF 无换行（最后一帧不带 \n 就关 stdin）─────────────────────────
{
  const e = startEngine({ tag: 'pr3', agent: path.join(root, 'agent3'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e.sleep(1200);
  e.transcript.push({ t: Date.now(), dir: 'note', obj: { step: 'write-no-newline-then-close' } });
  e.proc.stdin.write(JSON.stringify({ type: 'get_state', id: 'eof-no-newline' }));
  e.close();
  const exit = await e.waitExit(8000);
  const hits = e.transcript.filter((x) => x.dir === 'out' && x.obj.type === 'response' && x.obj.id === 'eof-no-newline');
  result.cases.push({ case: 'eof-without-newline', id: 'eof-no-newline', responses: hits.length,
    exit, stdoutLines: e.transcript.filter((x) => x.dir === 'out').length });
  mkdirp(root);
  fs.writeFileSync(path.join(root, 'case3-eof.json'), JSON.stringify({
    exit, responses: hits, stdoutLines: e.transcript.filter((x) => x.dir === 'out'),
    stderr: e.getStderr(), transcript: e.transcript }, null, 1));
  // 对照：带换行后关 stdin 的正常 EOF
  const e2 = startEngine({ tag: 'pr3b', agent: path.join(root, 'agent3b'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e2.sleep(1200);
  const ok = await e2.request({ type: 'get_state', id: 'eof-with-newline' });
  e2.close();
  const exit2 = await e2.waitExit(8000);
  result.cases.push({ case: 'eof-with-newline', id: 'eof-with-newline', responses: ok.success === true ? 1 : 0, exit: exit2 });
  fs.writeFileSync(path.join(root, 'case3b-eof.json'), JSON.stringify({ exit: exit2, transcript: e2.transcript, stderr: e2.getStderr() }, null, 1));
}

// ── Case 4：旧代退出后新代响应（引擎进程代际隔离；App 侧见报告）────────────
{
  const e1 = startEngine({ tag: 'pr4a', agent: path.join(root, 'agent4a'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e1.sleep(1200);
  const r1 = await e1.request({ type: 'get_state', id: 'gen1-state' });
  e1.proc.kill();
  const ex1 = await e1.waitExit(5000);
  const e2 = startEngine({ tag: 'pr4b', agent: path.join(root, 'agent4b'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  await e2.sleep(1200);
  const r2 = await e2.request({ type: 'get_state', id: 'gen2-state' });
  result.cases.push({ case: 'generation-isolation', gen1Success: r1.success === true, gen1Exit: ex1,
    gen2Success: r2.success === true, note: 'engine process has no cross-generation state; App generation guard is source-verified (engine_service.dart _owns/_publishes), Flutter runtime not run here' });
  await finish(e2, path.join(root, 'case4-gen2.json'));
}

mkdirp(path.join(BASE, 'probes', 'out'));
fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-r.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
