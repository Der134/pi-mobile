const fs = require('fs');
const readline = require('readline');
const root = process.env.HOME;
let sessionFile = null, cwd = process.cwd();
function log(type, extra = {}) {
  fs.appendFileSync(root + '/child-trace.jsonl', JSON.stringify({time: Date.now(), pid: process.pid, type, ...extra}) + '\n');
}
function waitGate(name) {
  return new Promise(resolve => {
    function check() {
      if (!fs.existsSync(root + '/' + name)) resolve(); else setTimeout(check, 20);
    }
    check();
  });
}
log('spawn', {cwd});
process.on('SIGTERM', () => { log('sigterm'); process.exit(0); });
readline.createInterface({input: process.stdin}).on('line', async line => {
  const c = JSON.parse(line);
  log(c.type, {id: c.id, path: c.sessionPath});
  if (['prompt', 'steer', 'follow_up'].includes(c.type)) { log('MODEL_FORBIDDEN'); process.exit(99); }
  let data = {}, success = true;
  switch (c.type) {
    case 'switch_session':
      await waitGate('hold-switch');
      if (fs.existsSync(root + '/reject-switch')) { success = false; break; }
      sessionFile = c.sessionPath;
      cwd = JSON.parse(fs.readFileSync(sessionFile, 'utf8').split('\n')[0]).cwd;
      data = {sessionFile}; break;
    case 'set_session_name': await waitGate('hold-name'); break;
    case 'get_state': data = {sessionFile, cwd, sessionId: sessionFile, model: {id: 'fixed-local', provider: 'none'}, thinkingLevel: 'off'}; break;
    case 'get_commands': data = {commands: []}; break;
    case 'get_entries': data = {entries: []}; break;
    case 'get_session_stats': data = {contextUsage: null, cost: 0, totalMessages: 0}; break;
    case 'abort': break;
    case 'tail':
      process.stdout.write(JSON.stringify({type:'response', id:c.id, success:true, data:{tail:'received'}}), () => process.exit(0)); return;
    default: success = false;
  }
  if (c.id) process.stdout.write(JSON.stringify({type:'response', id:c.id, success, data, error: success ? undefined : 'fixture rejection'}) + '\n');
});
