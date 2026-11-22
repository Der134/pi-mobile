import { randomBytes } from 'node:crypto';
import { appendFile, readFile, realpath } from 'node:fs/promises';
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

  async function inspectProcess() {
    const info: any = {
      observedAt: new Date().toISOString(),
      execPath: process.execPath,
      ppid: process.ppid,
      managedRoot: path.join(home!, 'pipocket-lens-assets'),
    };
    const lensIndex = path.join(info.managedRoot, 'npm/node_modules/pi-lens/dist/index.js');
    for (const [key, value] of [
      ['execRealpath', info.execPath], ['managedRootRealpath', info.managedRoot],
      ['lensIndexRealpath', lensIndex],
    ]) {
      try { info[key] = await realpath(value); }
      catch (error: any) { info[key] = null; info[`${key}Error`] = { code: error?.code ?? null, message: String(error) }; }
    }
    info.lensIndex = lensIndex;
    info.parentCmdline = null;
    if (process.platform !== 'android') {
      info.parentCmdlineStatus = 'not-android';
    } else if (!info.execPath.includes('/com.pipocket.pipoc.codexlifecycle.debug-')) {
      info.parentCmdlineStatus = 'not-debug-package';
    } else {
      try {
        const parent = info.ppid;
        const status = await readFile(`/proc/${parent}/status`, 'utf8');
        const uid = /^Uid:\s+(\d+)/m.exec(status)?.[1];
        const comm = (await readFile(`/proc/${parent}/comm`, 'utf8')).trim();
        if (uid !== String(process.getuid?.()) || comm !== 'lifecycle.debug') {
          info.parentCmdlineStatus = 'parent-not-owned-debug-app';
        } else {
          const cmdline = await readFile(`/proc/${parent}/cmdline`, 'utf8');
          info.parentCmdline = cmdline.split('\0', 1)[0];
          info.parentCmdlineStatus = 'read-owned-debug-app';
        }
      } catch (error: any) {
        info.parentCmdlineStatus = 'error';
        info.parentCmdlineError = { code: error?.code ?? null, message: String(error) };
      }
    }
    return info;
  }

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
    const row = {
      kind, pid: process.pid, seq: rowSeq, time: new Date().toISOString(),
      cwd, trust, trustSource: current && contextError === null ? 'ctx.isProjectTrusted' : 'unknown',
      skippedTicks, contextError,
    };
    chain = chain.then(async () => {
      try {
        const diagnostic = await inspectProcess();
        await appendFile(target, JSON.stringify({ ...row, diagnostic }) + '\n', { encoding: 'utf8', mode: 0o600 });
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
