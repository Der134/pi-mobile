// W4 P-H：1.3 会话副本在目标 1.5.0 引擎上的读取/迁移/写入行为（无模型、无网络）。
// 输入：_scratch/f3-verify-2026-10-09/f3probe.jsonl（用户授权测试夹具，W3 同源，SHA256 923d2f4f…）。
// 纪律：不打印消息正文；只保留原始帧在证据 JSON；校验原件哈希不变。
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-h');
mkdirp(root);
const src = 'F:/workspace/pi-mobile/_scratch/f3-verify-2026-10-09/f3probe.jsonl';
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const srcHashBefore = sha(src);
const srcBytes = fs.readFileSync(src, 'utf8');
const lines = srcBytes.split('\n').filter((l) => l.trim());
const header = JSON.parse(lines[0]);
const sessionVersion = header.version;
const workspace = path.join(root, 'workspace');
mkdirp(workspace);
header.cwd = workspace;
lines[0] = JSON.stringify(header);
const copy = path.join(root, 'session', 'f3probe.copy.jsonl');
mkdirp(path.dirname(copy));
fs.writeFileSync(copy, lines.join('\n') + '\n');
const copyHashBefore = sha(copy);

const result = { probe: 'P-H', source: src, sourceHashBefore: srcHashBefore,
  fixture: { lines: lines.length, sessionVersion, branchEntries: lines.length - 1 },
  copyHashBefore, cases: [], errors: [] };

const e = startEngine({ tag: 'ph', agent: path.join(root, 'agent'), home: path.join(root, 'home'), cwd: workspace });
const ready = await e.request({ type: 'get_state' }, 180000);
result.cases.push({ case: 'engine-start', success: ready.success === true });
const sw = await e.request({ type: 'switch_session', sessionPath: copy }, 30000);
result.cases.push({ case: 'switch_session', success: sw.success === true, data: sw.data, error: sw.error });
const entries = await e.request({ type: 'get_entries' }, 30000);
const entryTypes = entries.success === true ? entries.data.entries.map((x) => x.type + (x.message ? ':' + x.message.role : '')) : null;
result.cases.push({ case: 'get_entries', success: entries.success === true, count: entries.data?.entries?.length ?? null, entryTypes, leafId: entries.data?.leafId ?? null });
const tree = await e.request({ type: 'get_tree' }, 30000);
const branches = tree.success === true ? tree.data.tree.map((n) => (n.entry?.id ?? '?') + ' children=' + (n.children?.length ?? 0)) : null;
result.cases.push({ case: 'get_tree', success: tree.success === true, branches, leafId: tree.data?.leafId ?? null });
const msgs = await e.request({ type: 'get_messages' }, 30000);
result.cases.push({ case: 'get_messages', success: msgs.success === true, count: msgs.data?.messages?.length ?? null });
const stats = await e.request({ type: 'get_session_stats' }, 30000);
result.cases.push({ case: 'get_session_stats', success: stats.success === true, keys: stats.data ? Object.keys(stats.data) : null });
const expPath = path.join(root, 'export', 'w4-ph-export.html');
mkdirp(path.dirname(expPath));
const exp = await e.request({ type: 'export_html', outputPath: expPath }, 30000);
result.cases.push({ case: 'export_html', success: exp.success === true, path: exp.data?.path ?? null, bytes: fs.existsSync(expPath) ? fs.statSync(expPath).size : null });
const forkMsgs = await e.request({ type: 'get_fork_messages' }, 30000);
result.cases.push({ case: 'get_fork_messages', success: forkMsgs.success === true, count: forkMsgs.data?.messages?.length ?? null });
const forkEntry = forkMsgs.success === true && forkMsgs.data.messages.length > 0 ? forkMsgs.data.messages[forkMsgs.data.messages.length - 1].entryId : null;
if (forkEntry) {
  const fork = await e.request({ type: 'fork', entryId: forkEntry }, 30000);
  result.cases.push({ case: 'fork', success: fork.success === true, dataKeys: fork.data ? Object.keys(fork.data) : null, error: fork.error });
} else {
  result.cases.push({ case: 'fork', success: null, note: 'no forkable user message returned' });
}
const clone = await e.request({ type: 'clone' }, 30000);
result.cases.push({ case: 'clone', success: clone.success === true, error: clone.error });
const rename = await e.request({ type: 'set_session_name', name: 'W4-PH-RENAMED' }, 30000);
const afterRename = await e.request({ type: 'get_state' }, 30000);
result.cases.push({ case: 'set_session_name', success: rename.success === true, sessionNameAfter: afterRename.data?.sessionName ?? null });
const fin = await finish(e, path.join(root, 'session-run.json'), { note: 'raw frames include session test text; not printed' });
const copyHashAfter = sha(copy);
result.after = { srcHashUnchanged: sha(src) === srcHashBefore, copyHashBefore, copyHashAfter,
  copyChanged: copyHashAfter !== copyHashBefore, exit: fin.exit, stderrBytes: fin.stderrLines };
fs.writeFileSync(path.join(BASE, 'probes', 'out', 'p-h.json'), JSON.stringify(result, null, 1));
console.log(JSON.stringify(result, null, 1));
