// W4 P-E：目标 pi 1.5.0 引擎上的扩展加载与对话框实测（无模型、无网络、隔离配置）。
// 覆盖：六包加载/注册（W1 固定版本 npm 树副本）、select/confirm/input/editor 往返、
// 取消、并发倒序回答、timeout 缺省与迟到回执、杀进程重启后旧 pending 不复活。
import fs from 'node:fs';
import path from 'node:path';
import { BASE, startEngine, finish, mkdirp } from './lib.mjs';

const root = path.join(BASE, 'probes', 'p-e');
const outRoot = path.join(root, 'out');
mkdirp(outRoot);
const EXT = path.join(BASE, 'probes', 'ext', 'w4-dialogs.ts');
const result = { probe: 'P-E', engine: '1.5.0 W3 candidate', scenarios: [], errors: [] };

function frames(e) {
  return e.transcript.filter((x) => x.dir === 'out' && x.obj.type === 'extension_ui_request');
}
async function waitReady(e) {
  const r = await e.request({ type: 'get_state' }, 180000);
  return { response: r, ok: r.success === true };
}
function readReport(p) {
  try { return JSON.parse(fs.readFileSync(p, 'utf8')); } catch { return null; }
}
async function waitDone(e, reportPath, ms = 90000) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    const r = readReport(reportPath);
    if (r && r.done) return r;
    await e.sleep(150);
  }
  return readReport(reportPath);
}

// ── 1. 六包加载/注册（宿主 extension loader）────────────────────────────
{
  const name = 'load';
  const e = startEngine({ tag: name, agent: path.join(root, 'agent-w1'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  const ready = await waitReady(e);
  const cmds = await e.request({ type: 'get_commands' }, 30000);
  const cmdsData = cmds.success === true ? cmds.data : null;
  const summary = {
    name, ready: ready.ok,
    get_commands: cmdsData ? {
      count: cmdsData.commands.length,
      bySource: cmdsData.commands.reduce((a, c) => { a[c.source] = (a[c.source] || 0) + 1; return a; }, {}),
      extensionCommands: cmdsData.commands.filter((c) => c.source === 'extension').length,
    } : { error: cmds.error },
    startupFrames: frames(e).map((f) => ({
      method: f.obj.method, key: f.obj.statusKey || f.obj.widgetKey,
      hasLines: Array.isArray(f.obj.widgetLines), text: f.obj.statusText ? f.obj.statusText.replace(/\u001b\[[0-9;]*m/g, '') : undefined,
      ansiPresent: /[\u001b]/.test(JSON.stringify(f.obj)),
    })),
    stderr: e.getStderr().slice(0, 3000),
  };
  const fin = await finish(e, path.join(outRoot, name + '.json'), { summary });
  result.scenarios.push(summary);
  console.log('load done', JSON.stringify(summary.get_commands));
}

// ── 2-7. 轻量 agent（只加载本次 -e 扩展）上的对话框场景 ──────────────────
async function runDialogScenario(name, scenario, { killAfterFirstPending = false } = {}) {
  const agent = path.join(root, 'agent-dialogs');
  const reportPath = path.join(outRoot, name + '.report.json');
  try { fs.unlinkSync(reportPath); } catch {}
  const e = startEngine({
    tag: name, agent, home: path.join(root, 'home'), cwd: path.join(root, 'cwd'),
    args: ['-e', EXT], env: { W4_SCENARIO: scenario, W4_PROBE_OUT: reportPath },
  });
  // session_start 只做登记；对话框由命令 /w4-dialog 在引擎就绪后触发。
  const ready = await waitReady(e);
  const prompted = await e.request({ type: 'prompt', message: '/w4-dialog' }, 30000);
  const responded = new Set();
  const late = { sent: false };
  let killReason = null;
  const t0 = Date.now();
  while (Date.now() - t0 < 120000) {
    for (const f of frames(e)) {
      const o = f.obj;
      if (responded.has(o.id)) continue;
      const title = String(o.title ?? '');
      const reply = (payload) => {
        responded.add(o.id);
        e.send({ type: 'extension_ui_response', id: o.id, ...payload });
        e.transcript.push({ t: Date.now(), dir: 'note', obj: { replying: o.id, title, payload } });
      };
      if (killAfterFirstPending && title.startsWith('W4-RESTART')) {
        killReason = 'pending-dialog-seen';
        e.proc.kill();
        break;
      }
      if (title.startsWith('W4-SELECT')) reply({ value: 'Alpha' });
      else if (title.startsWith('W4-CONFIRM')) reply({ confirmed: true });
      else if (title.startsWith('W4-INPUT')) reply({ value: 'typed-answer' });
      else if (title.startsWith('W4-EDITOR')) reply({ value: 'edited\ntext' });
      else if (title.startsWith('W4-CANCEL')) reply({ cancelled: true });
      else if (title.startsWith('W4-CONC-2')) reply({ value: 'conc-input' });
      else if (title.startsWith('W4-CONC-1')) { /* 先记下，等 CONC-2 答完再答（倒序） */ }
      else if (title.startsWith('W4-AFTER-TIMEOUT')) reply({ confirmed: true });
      else if (title.startsWith('W4-TIMEOUT') && !late.sent) {
        const r = readReport(reportPath);
        const timedOut = r && r.steps && r.steps.some((s) => s.name === 'timeout-select');
        if (timedOut) {
          late.sent = true;
          // 引擎侧 timeout 已 resolve 并删除 pending；此刻发迟到回执应被忽略。
          e.send({ type: 'extension_ui_response', id: o.id, value: 'A' });
          e.transcript.push({ t: Date.now(), dir: 'note', obj: { lateReplyTo: o.id, note: 'sent after engine timeout' } });
        }
      }
    }
    // 并发倒序：等 CONC-2 已答，再答 CONC-1
    if (scenario === 'concurrent' && !responded.has('__conc1')) {
      const conc2 = frames(e).find((f) => String(f.obj.title).startsWith('W4-CONC-2') && responded.has(f.obj.id));
      if (conc2) {
        const c1 = frames(e).find((f) => String(f.obj.title).startsWith('W4-CONC-1'));
        if (c1 && !responded.has(c1.obj.id)) {
          responded.add(c1.obj.id); responded.add('__conc1');
          e.send({ type: 'extension_ui_response', id: c1.obj.id, confirmed: true });
          e.transcript.push({ t: Date.now(), dir: 'note', obj: { replying: c1.obj.id, title: 'W4-CONC-1', payload: { confirmed: true }, order: 'reverse' } });
        }
      }
    }
    const r = readReport(reportPath);
    if (killReason) break;
    if (r && r.done) break;
    await e.sleep(150);
  }
  const fin = await finish(e, path.join(outRoot, name + '.json'), { report: readReport(reportPath), killReason });
  const summary = {
    name, scenario, ready: ready.ok, report: readReport(reportPath), killReason,
    dialogFrames: frames(e).map((f) => ({ method: f.obj.method, title: f.obj.title, id: f.obj.id, timeout: f.obj.timeout })),
    responsesSent: e.transcript.filter((x) => x.dir === 'note' && x.obj.replying).map((x) => x.obj),
    stderr: e.getStderr().slice(0, 2000),
  };
  result.scenarios.push(summary);
  console.log(name, 'done', JSON.stringify(summary.report?.steps?.map((s) => [s.name, s.ok, s.value])));
  return { summary, engine: e };
}

await runDialogScenario('select', 'select');
await runDialogScenario('confirm', 'confirm');
await runDialogScenario('input', 'input');
await runDialogScenario('editor', 'editor');
await runDialogScenario('cancel', 'cancel');
await runDialogScenario('concurrent', 'concurrent');
await runDialogScenario('timeout', 'timeout');
await runDialogScenario('restart', 'restart-wait', { killAfterFirstPending: true });
// 重启后新进程可服务（旧 pending 不会跨进程复活）
{
  const e = startEngine({ tag: 'restart-after', agent: path.join(root, 'agent-dialogs'), home: path.join(root, 'home'), cwd: path.join(root, 'cwd') });
  const ready = await waitReady(e);
  const cmds = await e.request({ type: 'get_commands' }, 30000);
  result.scenarios.push({ name: 'restart-after', ready: ready.ok, get_commands_success: cmds.success === true });
  await finish(e, path.join(outRoot, 'restart-after.json'));
}

fs.writeFileSync(path.join(outRoot, 'p-e.json'), JSON.stringify(result, null, 1));
console.log('P-E complete');
