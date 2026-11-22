import { randomBytes } from 'node:crypto';
import { appendFile } from 'node:fs/promises';
import path from 'node:path';

export default async function (pi: any) {
  const home = process.env.HOME;
  if (!home || !path.isAbsolute(home)) throw new Error('heartbeat requires an absolute private HOME');

  const id = `${process.pid}-${Date.now()}-${randomBytes(6).toString('hex')}`;
  const target = path.join(home, `probe-pi-heartbeat-${id}.jsonl`);
  const errors = `${target}.errors.jsonl`;
  let seq = 0;
  let context: any = null;
  let chain: Promise<void> = Promise.resolve();
  let tickPending = false;
  let skippedTicks = 0;

  function record(kind: string): Promise<void> {
    const current = context;
    let cwd = process.cwd();
    let trust: boolean | null = null;
    let contextError: string | null = null;
    try {
      if (current) {
        cwd = current.cwd;
        trust = current.isProjectTrusted();
      }
    } catch (error) {
      contextError = String(error);
    }
    const rowSeq = ++seq;
    const row = JSON.stringify({
      kind, pid: process.pid, seq: rowSeq, time: new Date().toISOString(),
      cwd, trust, trustSource: current && contextError === null ? 'ctx.isProjectTrusted' : 'unknown',
      skippedTicks, contextError,
    }) + '\n';
    chain = chain.then(async () => {
      try {
        await appendFile(target, row, { encoding: 'utf8', mode: 0o600 });
        if (contextError !== null) {
          await appendFile(errors, JSON.stringify({ time: new Date().toISOString(), pid: process.pid,
            seq: rowSeq, kind, error: contextError }) + '\n', { encoding: 'utf8', mode: 0o600 });
        }
      } catch (error) {
        const detail = JSON.stringify({ time: new Date().toISOString(), pid: process.pid, seq: rowSeq, kind, error: String(error) }) + '\n';
        try { await appendFile(errors, detail, { encoding: 'utf8', mode: 0o600 }); }
        catch { process.stderr.write('heartbeat: diagnostic write failed\n'); }
      }
    });
    return chain;
  }

  await record('module_init');
  const timer = setInterval(() => {
    if (tickPending) { skippedTicks++; return; }
    tickPending = true;
    void record('heartbeat').finally(() => { tickPending = false; });
  }, 1000);
  timer.unref();

  pi.on('session_start', async (_event: unknown, ctx: unknown) => {
    context = ctx;
    await record('session_start');
  });
  pi.on('session_shutdown', async () => {
    clearInterval(timer);
    await record('session_shutdown');
  });
}
