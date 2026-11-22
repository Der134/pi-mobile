// DS2-R11 probe: logs extension provenance and tool inventory at session start.
// Test-only; loaded through engine_args.json --extension with a probe- prefix.
import fs from 'node:fs';

const LOG = process.env.PROBE_LOG || '/data/user/0/com.pipocket.pipoc.leadrecheck.debug/files/probe-six.log';
const write = (obj) => {
  try { fs.appendFileSync(LOG, JSON.stringify({ at: Date.now(), pid: process.pid, ...obj }) + '\n'); }
  catch (error) { console.error('probe write failed', String(error)); }
};

export default function probe(pi) {
  pi.on('session_start', async (_event, ctx) => {
    write({ ev: 'session_start', cwd: ctx?.cwd ?? null, trusted: ctx?.isProjectTrusted?.() ?? null });
    try {
      const commands = (pi.getCommands?.() ?? []).map((c) => ({
        name: c.name, source: c.source, path: c.sourceInfo?.path ?? null,
        sourceName: c.sourceInfo?.source ?? null,
      }));
      write({ ev: 'commands', count: commands.length, commands });
    } catch (error) { write({ ev: 'commands_error', error: String(error) }); }
    try {
      const all = (pi.getAllTools?.() ?? []).map((t) => ({
        name: t.name, source: t.sourceInfo?.source ?? null, path: t.sourceInfo?.path ?? null,
        namespace: t.namespace ?? null, exposure: t.exposure ?? null,
      }));
      write({ ev: 'all_tools', count: all.length, tools: all });
    } catch (error) { write({ ev: 'all_tools_error', error: String(error) }); }
    try {
      write({ ev: 'active_tools', tools: pi.getActiveTools?.() ?? null });
    } catch (error) { write({ ev: 'active_tools_error', error: String(error) }); }
  });
}
