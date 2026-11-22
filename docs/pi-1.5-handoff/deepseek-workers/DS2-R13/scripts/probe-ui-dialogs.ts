// DS2-R13 probe: drive every blocking extension-UI dialog primitive once.
// Triggered by the local command /probe-dialogs (no model call needed).
// Test-only; loaded through engine_args.json --extension with a probe- prefix.
import fs from 'node:fs';

const LOG = process.env.PROBE_LOG || '/data/user/0/com.pipocket.pipoc.leadrecheck.debug/files/probe-ui-dialogs.log';
const write = (obj) => {
  try { fs.appendFileSync(LOG, JSON.stringify({ at: Date.now(), pid: process.pid, ...obj }) + '\n'); }
  catch (error) { console.error('probe write failed', String(error)); }
};

export default function probe(pi) {
  write({ ev: 'loaded' });
  pi.registerCommand('probe-dialogs', {
    description: 'Drive every extension UI dialog primitive once (select/input/confirm/editor).',
    handler: async (_args, ctx) => {
      write({ ev: 'command_start' });
      try { write({ ev: 'select', value: await ctx.ui.select('probe-select-title', ['probe-opt-A', 'probe-opt-B']) }); }
      catch (e) { write({ ev: 'select_error', error: String(e) }); }
      try { write({ ev: 'input', value: await ctx.ui.input('probe-input-title', 'probe-placeholder') }); }
      catch (e) { write({ ev: 'input_error', error: String(e) }); }
      try { write({ ev: 'confirm', value: await ctx.ui.confirm('probe-confirm-title', 'probe-confirm-message') }); }
      catch (e) { write({ ev: 'confirm_error', error: String(e) }); }
      try { write({ ev: 'editor', value: await ctx.ui.editor('probe-editor-title', 'probe-prefill') }); }
      catch (e) { write({ ev: 'editor_error', error: String(e) }); }
      write({ ev: 'done' });
    },
  });
  pi.on('session_start', async () => { write({ ev: 'session_start' }); });
}
